import { currencyFormatter } from "../../../helpers";
import { useGlobalContext } from "../../../context/GlobalContext";
import { useEffect } from "react";
import { Check, Trash2, X } from "lucide-react";

// ── Design tokens (mirrors OptionChainTable) ─────────────────────────────────
const TH_BG   = "#e2e8f0";
const TH_TEXT = "#334155";
const BD      = "1px solid #e2e8f0";
const BD_DARK = "1px solid #cbd5e1";

const ClientTable = (props) => {
  const { currentData } = props;
  useGlobalContext();

  const handleInputChange = (e, index) => {
    const { name, value } = e.target;
    const updatedList = [...props.clientTableData];
    updatedList[index][name] = value;

    const quantity = +updatedList[index]["Quantity"];
    const ltp = currentData?.ltp;
    const lotSize = +currentData?.lotSize;
    const isSell = currentData?.orderSide === "Sell";

    const requiredMargin =
      !currentData ||
        !Object.keys(currentData).length ||
        props?.Ltp === undefined ||
        !ltp ||
        quantity <= 0 ||
        isSell
        ? "-"
        : ltp * quantity * lotSize;

    updatedList[index].requiredMargin = requiredMargin;
    props.setClientTableData(updatedList);
  };

  const removeOrder = (client_id) => {
    props.setClientTableData((prev) =>
      prev.filter((item) => item.ClientId != client_id)
    );
  };

  const checkOrderStatus = (index, stockData, requiredMargin) => {
    const margin = props.clientTableData[index]["CashMargin"];
    const isValidStatus =
      !stockData ||
        !Object.keys(stockData).length ||
        stockData?.orderSide === "Sell" ||
        requiredMargin === "-"
        ? true
        : requiredMargin > margin
          ? false
          : true;

    if (isValidStatus)
      return (
        <Check
          size={14}
          className="border h-5 w-5 bg-green-100 rounded-full border-green-600 text-green-700 font-bold p-1"
        />
      );
    return (
      <X
        size={14}
        className="border h-5 w-5 bg-red-100 rounded-full border-red-600 text-red-700 font-bold p-1"
      />
    );
  };

  useEffect(() => {
    if (!Array.isArray(props.clientTableData)) return;
    props.setClientTableData((prev) =>
      prev.map((item) => {
        const quantity = +item["Quantity"];
        const ltp = currentData?.ltp;
        const lotSize = +currentData?.lotSize;
        const isSell = currentData?.orderSide === "Sell";
        const requiredMargin =
          !currentData ||
            !Object.keys(currentData).length ||
            props?.Ltp === undefined ||
            !ltp ||
            quantity <= 0 ||
            isSell
            ? "-"
            : ltp * quantity * lotSize;
        return { ...item, requiredMargin };
      })
    );
  }, [currentData]);

  // ── column definitions ───────────────────────────────────────────────────
  const cols = [
    { label: "BROKER",      width: "7%"  },
    { label: "CLIENT ID",   width: "14%" },
    { label: "NO. OF LOTS", width: "13%" },
    { label: "TOTAL QTY",   width: "11%" },
    { label: "MARGIN",      width: "14%" },
    { label: "REQ. MARGIN", width: "16%" },
    { label: "STATUS",      width: "10%" },
    { label: "ACTION",      width: "8%"  },
  ];

  return (
    <div
      className="w-full overflow-x-auto"
      style={{ border: "1px solid #cbd5e1", borderRadius: 6, fontSize: 12 }}
    >
      <table className="w-full border-collapse" style={{ minWidth: 640 }}>

        {/* ── header (sticky, no z-index to avoid dropdown clash) ─────────── */}
        <thead className="sticky top-0">
          <tr>
            {cols.map((col, i) => (
              <th
                key={col.label}
                style={{
                  height: 35,
                  width: col.width,
                  backgroundColor: TH_BG,
                  color: TH_TEXT,
                  textAlign: "center",
                  fontWeight: 600,
                  fontSize: 11,
                  letterSpacing: "0.04em",
                  borderBottom: BD_DARK,
                  borderRight: i < cols.length - 1 ? BD_DARK : "none",
                  padding: "0 8px",
                  whiteSpace: "nowrap",
                }}
              >
                {col.label}
              </th>
            ))}
          </tr>
        </thead>

        {/* ── body ────────────────────────────────────────────────────────── */}
        <tbody>
          {props.clientTableData.length === 0 ? (
            <tr>
              <td
                colSpan={8}
                style={{
                  textAlign: "center",
                  padding: "32px 0",
                  color: "#94a3b8",
                  fontWeight: 500,
                  fontSize: 13,
                }}
              >
                No clients added
              </td>
            </tr>
          ) : (
            props.clientTableData.map((item, index) => {
              const isLast = index === props.clientTableData.length - 1;
              const rowBd = isLast ? "none" : BD;

              /* helper so each td gets consistent base styles */
              const td = (extra = {}) => ({
                height: 32,
                borderBottom: rowBd,
                borderRight: BD,
                padding: "0 10px",
                textAlign: "center",
                verticalAlign: "middle",
                color: "#334155",
                ...extra,
              });

              return (
                <tr
                  key={index}
                  style={{
                    backgroundColor: index % 2 === 0 ? "#ffffff" : "#f8fafc",
                  }}
                  onMouseEnter={(e) =>
                    (e.currentTarget.style.backgroundColor = "#f1f5f9")
                  }
                  onMouseLeave={(e) =>
                    (e.currentTarget.style.backgroundColor =
                      index % 2 === 0 ? "#ffffff" : "#f8fafc")
                  }
                >
                  {/* Broker logo */}
                  <td style={td({ textAlign: "center" })}>
                    <img
                      src={`images/brokers/${item["Broker"].toLowerCase()}.png`}
                      width={22}
                      height={22}
                      style={{ borderRadius: "50%", display: "inline-block" }}
                      alt={item["Broker"]}
                    />
                  </td>

                  {/* Client ID */}
                  <td style={td({ fontWeight: 600, textAlign: "left" })}>
                    {item["ClientId"]}
                  </td>

                  {/* No. of Lots – editable input */}
                  <td style={td({ textAlign: "center" })}>
                    <input
                      name="Quantity"
                      value={
                        item["Quantity"] && +item["Quantity"] <= 0
                          ? 0
                          : item["Quantity"]
                      }
                      onChange={(e) => handleInputChange(e, index)}
                      style={{
                        width: 76,
                        height: 24,
                        border: "1px solid #cbd5e1",
                        borderRadius: 4,
                        padding: "0 8px",
                        outline: "none",
                        fontSize: 12,
                        color: "#1e293b",
                        textAlign: "center",
                        backgroundColor: "#fff",
                      }}
                      onFocus={(e) => (e.target.style.borderColor = "#0d9488")}
                      onBlur={(e)  => (e.target.style.borderColor = "#cbd5e1")}
                    />
                  </td>

                  {/* Total Qty */}
                  <td style={td()}>
                    {+item["Quantity"] * props.lotSize <= 0
                      ? 0
                      : +item["Quantity"] * props.lotSize}
                  </td>

                  {/* Margin */}
                  <td style={td()}>
                    {currencyFormatter(item["CashMargin"], 2)}
                  </td>

                  {/* Required Margin */}
                  <td style={td({ fontWeight: 600 })}>
                    {item.requiredMargin === "-" || !item?.requiredMargin
                      ? "-"
                      : currencyFormatter(item.requiredMargin?.toFixed(2))}
                  </td>

                  {/* Status icon */}
                  <td style={td()}>
                    <div
                      style={{
                        display: "flex",
                        justifyContent: "center",
                        alignItems: "center",
                      }}
                    >
                      {checkOrderStatus(index, currentData, item.requiredMargin)}
                    </div>
                  </td>

                  {/* Delete action */}
                  <td style={{ ...td(), borderRight: "none" }}>
                    <button
                      type="button"
                      title="Remove client"
                      onClick={() => removeOrder(item.ClientId)}
                      style={{
                        display: "inline-flex",
                        alignItems: "center",
                        justifyContent: "center",
                        color: "#dc2626",
                        background: "none",
                        border: "none",
                        cursor: "pointer",
                        padding: 4,
                        borderRadius: 4,
                        transition: "background 0.15s",
                      }}
                      onMouseEnter={(e) =>
                        (e.currentTarget.style.backgroundColor = "#fee2e2")
                      }
                      onMouseLeave={(e) =>
                        (e.currentTarget.style.backgroundColor = "transparent")
                      }
                    >
                      <Trash2 size={15} />
                    </button>
                  </td>
                </tr>
              );
            })
          )}
        </tbody>
      </table>
    </div>
  );
};

export default ClientTable;

