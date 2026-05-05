import { TrendingDown, TrendingUp } from "lucide-react";

const cellBorder = "border border-slate-200";
const thBase =
  "px-2.5 py-2 text-left align-middle text-[11px] font-semibold uppercase tracking-wide text-slate-600 sm:px-3 sm:text-xs";
const tdBase =
  "px-2.5 py-2 align-middle sm:px-3";

const SymbolCard = ({
  symbolName,
  percentageChange,
  ltp,
  sign,
  unitChange,
  buySell,
  stats,
}) => {
  const name = symbolName == "Symbol" ? "-" : symbolName;
  const nameStr = name != null ? String(name) : "-";
  const isUp = sign !== "-";
  const trendColor = isUp ? "text-emerald-700" : "text-rose-600";
  const trendIconWrap = isUp
    ? "bg-emerald-500/12 text-emerald-700"
    : "bg-rose-500/12 text-rose-600";
  const sideBg = buySell
    ? "from-wealth-50/95 via-teal-50/70 to-teal-50/30"
    : "from-rose-50/95 via-orange-50/50 to-orange-50/20";

  const pct =
    percentageChange != null && !Number.isNaN(Number(percentageChange))
      ? Number(percentageChange).toFixed(2)
      : null;
  const unit =
    unitChange != null && !Number.isNaN(Number(unitChange))
      ? Number(unitChange).toFixed(2)
      : null;

  const hasStats = Array.isArray(stats) && stats.length > 0;
  const statTh = `${thBase} ${cellBorder} bg-slate-100/95 text-slate-600`;
  const statTd = `${tdBase} ${cellBorder} bg-white text-slate-900`;

  return (
    <section
      className="flex w-full min-w-0 flex-nowrap items-stretch overflow-x-auto rounded-lg border border-slate-400 bg-white shadow-[0_1px_3px_rgba(15,23,42,0.06)]"
      aria-label="Selected symbol and live stats"
    >
      <div
        className={`min-h-[2.75rem] shrink-0 items-center gap-2 bg-gradient-to-r p-3 ${sideBg} ${
          hasStats ? "border-r border-slate-400" : ""
        }`}
        aria-label={`Quote: ${nameStr}, LTP ${ltp ?? "—"}, change ${unit ?? "—"}${pct != null ? ` (${pct}%)` : ""}`}
      >
        <div className='flex gap-1 font-bold items-center justify-between bg-white border border-gray-300 rounded-[5px] px-1.5 py-[3px]'>
        <span
          className=""
          title={nameStr}
        >
          <span className='pr-1'>{nameStr}</span>
        </span>
        <p
          className="text-[16px] border-l-2 border-gray-300 pl-1 text-wealth-800"
          title={ltp != null && ltp !== "" ? String(ltp) : undefined}
        >
          {ltp != null && ltp !== "" ? ltp : "—"}
        </p>
        </div>
        
        <div className="flex items-center gap-1.5 sm:gap-2 mt-1">
          <span
            className={`inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-md ${trendIconWrap}`}
            aria-hidden
          >
            {isUp ? (
              <TrendingUp className="h-4 w-4 stroke-[3]" />
            ) : (
              <TrendingDown className="h-4 w-4 stroke-[3]" />
            )}
          </span>
          <div
            className={`flex items-baseline gap-x-1 text-xs font-semibold tabular-nums leading-none sm:text-sm ${trendColor}`}
          >
            <span>
              {isUp ? "+" : ""}
              {unit ?? "—"}
            </span>
            <span className="font-normal text-slate-400">·</span>
            <span>
              {pct != null ? (
                <>
                  {isUp ? "+" : ""}
                  {pct}%
                </>
              ) : (
                "—"
              )}
            </span>
          </div>
        </div>
      </div>

      {hasStats ? (
        <div className="min-w-0 flex-1 overflow-x-auto">
          <table className="h-full min-w-max w-full border-collapse text-sm">
            <caption className="sr-only">
              Market statistics for {nameStr}
            </caption>
            <thead>
              <tr>
                {stats.map((row, i) => (
                  <th key={`h-${row.label}-${i}`} scope="col" className={statTh}>
                    {row.label}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              <tr>
                {stats.map((row, i) => {
                  const valueStr =
                    row.value != null && row.value !== ""
                      ? String(row.value)
                      : "—";
                  return (
                    <td
                      key={`d-${row.label}-${i}`}
                      className={`${statTd} text-sm font-semibold tabular-nums sm:text-base ${
                        row.emphasis === "success" ? "text-wealth-800" : ""
                      }`}
                      title={`${row.label}: ${valueStr}`}
                    >
                      {row.value}
                    </td>
                  );
                })}
              </tr>
            </tbody>
          </table>
        </div>
      ) : null}
    </section>
  );
};

export default SymbolCard;

