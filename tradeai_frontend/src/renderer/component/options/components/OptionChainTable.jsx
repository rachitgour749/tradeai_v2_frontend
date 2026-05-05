import React, {
  useState,
  useRef,
  useCallback,
  forwardRef,
  useImperativeHandle,
  useMemo,
  useEffect,
} from "react";
import { currencyFormatter, numberFormatter } from "../../../helpers";

// ─────────────────────────────────────────────────────────────────────────────
// OptionChainTable – drop-in AgGrid replacement
//
// FIX: Uses a split header-table + body-table approach instead of CSS sticky
// because `border-collapse` breaks `position: sticky` on thead in Chromium.
// Both tables share the same column widths via tableLayout:'fixed'.
//
// Exposed ref API (matches AgGrid's gridRef.current.api):
//   setRowData(data[])
//   getRowNode(strikeRate)  →  { data, setDataValue(field, value) }
//   forEachNode(callback)
//   getDisplayedRowCount()
//   ensureIndexVisible(index, position)
// ─────────────────────────────────────────────────────────────────────────────

const CALL_BG       = "#ecfdf5";
const CALL_TEXT     = "#064e3b";
const CALL_FLASH    = "#6ee7b7";
const PUT_BG        = "#fff1f2";
const PUT_TEXT      = "#881337";
const PUT_FLASH     = "#fca5a5";
const STRIKE_BG     = "#e2e8f0";
const STRIKE_ATM_BG = "#fbbf24";
const BD            = "1px solid #e2e8f0";
const BD_BOTTOM     = "1px solid #f1f5f9";

// Column widths – must match in BOTH tables
const COL_W = ["20%", "20%", "20%", "20%", "20%"];

// ── small chip button shown on row hover ──────────────────────────────────────
const ChipBtn = ({ label, color, bg, hoverBg, onClick }) => (
  <button
    onClick={onClick}
    style={{
      fontSize: 10,
      fontWeight: 700,
      lineHeight: 1,
      padding: "2px 7px",
      borderRadius: 3,
      border: `1px solid ${color}`,
      color,
      backgroundColor: bg,
      cursor: "pointer",
      whiteSpace: "nowrap",
      transition: "background 0.15s",
      flexShrink: 0,
    }}
    onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = hoverBg)}
    onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = bg)}
  >
    {label}
  </button>
);

// ── LTP cell: [Buy | price | Sell] layout ────────────────────────────────────
const LTPCell = ({ value, side, strikeRate, row, onCellValueChanged, bgNormal, bgFlash, text, isFlashing }) => {
  const displayValue = value === 0 ? "-" : currencyFormatter(value);
  const ltpType = side === "call" ? "Call_LTP" : "PUT_LTP";

  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        width: "100%",
        height: "100%",
        padding: "0 4px",
        gap: 2,
        backgroundColor: isFlashing ? bgFlash : bgNormal,
        transition: "background-color 0.6s ease",
      }}
    >
      {/* Buy chip – left */}
      <ChipBtn
        label="B"
        color="#16a34a"
        bg="#dcfce7"
        hoverBg="#bbf7d0"
        onClick={() => onCellValueChanged(value, "Buy", "true", ltpType, row, strikeRate)}
      />

      {/* LTP price – center */}
      <span style={{ color: text, fontWeight: 500, fontSize: 12, flex: 1, textAlign: "center" }}>
        {displayValue}
      </span>

      {/* Sell chip – right */}
      <ChipBtn
        label="S"
        color="#dc2626"
        bg="#fee2e2"
        hoverBg="#fecaca"
        onClick={() => onCellValueChanged(value, "Sell", "true", ltpType, row, strikeRate)}
      />
    </div>
  );
};


const OptionChainTable = forwardRef(function OptionChainTable(
  { rowData: rowDataProp, onCellValueChanged, atmPrice },
  ref
) {
  const [rowData, setRowData]       = useState([]);
  const [filterText, setFilterText] = useState("");
  const [sortDir, setSortDir]       = useState(null);
  const [flashCells, setFlashCells] = useState({});

  const rowDataRef  = useRef([]);
  const bodyDivRef  = useRef(null);  // the scrolling div (for ensureIndexVisible)

  // ── sync external rowData prop ────────────────────────────────────────────
  useEffect(() => {
    const arr = Array.isArray(rowDataProp) ? rowDataProp : [];
    rowDataRef.current = arr;
    setRowData([...arr]);
  }, [rowDataProp]);

  // ── flash helper ──────────────────────────────────────────────────────────
  const flashCell = useCallback((key) => {
    setFlashCells((f) => ({ ...f, [key]: true }));
    setTimeout(() => {
      setFlashCells((f) => { const n = { ...f }; delete n[key]; return n; });
    }, 650);
  }, []);

  // ── expose AgGrid-compatible API ──────────────────────────────────────────
  useImperativeHandle(ref, () => ({
    api: {
      setRowData: (data) => {
        const arr = Array.isArray(data) ? data : [];
        rowDataRef.current = arr;
        setRowData([...arr]);
      },
      getRowNode: (strikeRate) => ({
        data: rowDataRef.current.find((r) => r.strikes === strikeRate),
        setDataValue: (field, value) => {
          const idx = rowDataRef.current.findIndex((r) => r.strikes === strikeRate);
          if (idx !== -1) {
            rowDataRef.current = rowDataRef.current.map((r, i) =>
              i === idx ? { ...r, [field]: value } : r
            );
            flashCell(`${strikeRate}_${field}`);
            setRowData([...rowDataRef.current]);
          }
        },
      }),
      forEachNode: (callback) => {
        rowDataRef.current.forEach((data) => callback({ data }));
      },
      getDisplayedRowCount: () => rowDataRef.current.length,
      ensureIndexVisible: (index, position) => {
        if (!bodyDivRef.current) return;
        const rows = bodyDivRef.current.querySelectorAll("tbody tr");
        const target = rows[Math.max(0, index)];
        if (target) {
          target.scrollIntoView({
            block: position === "middle" ? "center" : "start",
            behavior: "smooth",
          });
        }
      },
    },
  }), [flashCell]);

  // ── filter + sort ─────────────────────────────────────────────────────────
  const displayedRows = useMemo(() => {
    let data = [...rowData];
    const q = filterText.trim();
    if (q) data = data.filter((r) => String(r.strikes).includes(q));
    if (sortDir === "asc")  data = data.slice().sort((a, b) => a.strikes - b.strikes);
    if (sortDir === "desc") data = data.slice().sort((a, b) => b.strikes - a.strikes);
    return data;
  }, [rowData, filterText, sortDir]);

  const toggleSort = () =>
    setSortDir((p) => (p === null ? "asc" : p === "asc" ? "desc" : null));

  const isFlash = (strike, field) => !!flashCells[`${strike}_${field}`];

  // ── shared colgroup (both tables MUST use same widths for alignment) ───────
  const Colgroup = () => (
    <colgroup>
      {COL_W.map((w, i) => <col key={i} style={{ width: w }} />)}
    </colgroup>
  );

  // ── shared th styles ──────────────────────────────────────────────────────
  const thStyle = (bg, color, extra = {}) => ({
    height: 35,
    backgroundColor: bg,
    color,
    textAlign: "center",
    fontWeight: 600,
    fontSize: 12,
    borderBottom: "1.5px solid #cbd5e1",
    borderRight: BD,
    padding: "0 6px",
    ...extra,
  });

  // ── render ────────────────────────────────────────────────────────────────
  return (
    <div style={{ display: "flex", flexDirection: "column", width: "100%", height: "100%", overflow: "hidden", fontSize: 12 }}>

      {/* ── FIXED HEADER TABLE (never scrolls) ───────────────────────────── */}
      <div style={{ flexShrink: 0 }}>
        <table style={{ width: "100%", tableLayout: "fixed", borderCollapse: "collapse" }}>
          <Colgroup />
          <thead>
            {/* Column name row */}
            <tr>
              <th style={thStyle(CALL_BG, CALL_TEXT)}>OI</th>
              <th style={thStyle(CALL_BG, CALL_TEXT)}>Call LTP</th>
              <th
                style={thStyle(STRIKE_BG, "#000", { cursor: "pointer", userSelect: "none", fontWeight: 700 })}
                onClick={toggleSort}
              >
                Strikes&nbsp;
                {sortDir === "asc"  && <span style={{ fontSize: 9 }}>▲</span>}
                {sortDir === "desc" && <span style={{ fontSize: 9 }}>▼</span>}
                {sortDir === null   && <span style={{ fontSize: 9, opacity: 0.4 }}>⇅</span>}
              </th>
              <th style={thStyle(PUT_BG, PUT_TEXT)}>Put LTP</th>
              <th style={thStyle(PUT_BG, PUT_TEXT, { borderRight: "none" })}>OI</th>
            </tr>

            {/* Floating filter row */}
            <tr>
              <td style={{ height: 30, backgroundColor: CALL_BG, borderBottom: "1px solid #cbd5e1", borderRight: BD }} />
              <td style={{ height: 30, backgroundColor: CALL_BG, borderBottom: "1px solid #cbd5e1", borderRight: BD }} />
              <td style={{ height: 30, backgroundColor: "#f8fafc", borderBottom: "1px solid #cbd5e1", borderRight: BD, textAlign: "center", padding: "0 6px" }}>
                <input
                  type="text"
                  value={filterText}
                  onChange={(e) => setFilterText(e.target.value)}
                  placeholder="Filter…"
                  style={{ width: "90%", height: 20, border: "1px solid #cbd5e1", borderRadius: 3, padding: "0 6px", fontSize: 11, outline: "none" }}
                  onFocus={(e) => (e.target.style.borderColor = "#0d9488")}
                  onBlur={(e)  => (e.target.style.borderColor = "#cbd5e1")}
                />
              </td>
              <td style={{ height: 30, backgroundColor: PUT_BG, borderBottom: "1px solid #cbd5e1", borderRight: BD }} />
              <td style={{ height: 30, backgroundColor: PUT_BG, borderBottom: "1px solid #cbd5e1" }} />
            </tr>
          </thead>
        </table>
      </div>

      {/* ── SCROLLABLE BODY TABLE ─────────────────────────────────────────── */}
      <div ref={bodyDivRef} style={{ flex: 1, overflowY: "auto", overflowX: "hidden" }}>
        <table style={{ width: "100%", tableLayout: "fixed", borderCollapse: "collapse" }}>
          <Colgroup />
          <tbody>
            {displayedRows.length === 0 ? (
              <tr>
                <td colSpan={5} style={{ textAlign: "center", padding: "56px 0", color: "#94a3b8", fontSize: 13, fontWeight: 500, letterSpacing: "0.04em" }}>
                  NO DATA FOUND
                </td>
              </tr>
            ) : displayedRows.map((row, idx) => {
              const isAtm = row.strikes === atmPrice;
              return (
                <tr key={row.strikes ?? idx} style={{ height: 32 }}>

                  {/* Call OI */}
                  <td style={{
                    backgroundColor: isFlash(row.strikes, "call_oi") ? CALL_FLASH : CALL_BG,
                    textAlign: "center", color: CALL_TEXT,
                    transition: "background-color 0.6s ease",
                    borderRight: BD, borderBottom: BD_BOTTOM, padding: "0 6px",
                  }}>
                    {row.call_oi === 0 ? "-" : numberFormatter(row.call_oi)}
                  </td>

                  {/* Call LTP */}
                  <td style={{
                    backgroundColor: isFlash(row.strikes, "call_ltp") ? CALL_FLASH : CALL_BG,
                    transition: "background-color 0.6s ease",
                    borderRight: BD, borderBottom: BD_BOTTOM, padding: 0,
                  }}>
                    <LTPCell
                      value={row.call_ltp}
                      side="call"
                      strikeRate={row.strikes}
                      row={row}
                      onCellValueChanged={onCellValueChanged}
                      bgNormal={CALL_BG}
                      bgFlash={CALL_FLASH}
                      text={CALL_TEXT}
                      isFlashing={isFlash(row.strikes, "call_ltp")}
                    />
                  </td>

                  {/* Strikes */}
                  <td style={{
                    backgroundColor: isAtm ? STRIKE_ATM_BG : STRIKE_BG,
                    textAlign: "center", color: isAtm ? "#7c2d12" : "#000", fontWeight: 700,
                    borderRight: BD, borderBottom: BD_BOTTOM, padding: "0 6px",
                    boxShadow: isAtm ? "inset 0 0 0 1.5px #f59e0b" : "none",
                  }}>
                    {row.strikes}
                  </td>

                  {/* Put LTP */}
                  <td style={{
                    backgroundColor: isFlash(row.strikes, "put_ltp") ? PUT_FLASH : PUT_BG,
                    transition: "background-color 0.6s ease",
                    borderRight: BD, borderBottom: BD_BOTTOM, padding: 0,
                  }}>
                    <LTPCell
                      value={row.put_ltp}
                      side="put"
                      strikeRate={row.strikes}
                      row={row}
                      onCellValueChanged={onCellValueChanged}
                      bgNormal={PUT_BG}
                      bgFlash={PUT_FLASH}
                      text={PUT_TEXT}
                      isFlashing={isFlash(row.strikes, "put_ltp")}
                    />
                  </td>

                  {/* Put OI */}
                  <td style={{
                    backgroundColor: isFlash(row.strikes, "put_oi") ? PUT_FLASH : PUT_BG,
                    textAlign: "center", color: PUT_TEXT,
                    transition: "background-color 0.6s ease",
                    borderBottom: BD_BOTTOM, padding: "0 6px",
                  }}>
                    {row.put_oi === 0 ? "-" : numberFormatter(row.put_oi)}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
});

export default OptionChainTable;

