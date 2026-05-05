import { toast } from "react-toastify";

import { currencyFormatter } from "../../../../../helpers";

const groupColumnHeaders = [
  { id: 1, headerName: "BRKR" },
  { id: 2, headerName: "Client Id" },
  { id: 3, headerName: "Client Name" },
  { id: 4, headerName: "Cash Available" },
  { id: 5, headerName: "Invested Amount" },
  { id: 6, headerName: "Qty of Shares" },
];

const CashEquityGroups = ({ groupData = [], setGroupInputList }) => {
  return (
    <div className="w-full overflow-x-auto rounded-lg border border-slate-200">
      <table className="w-full border-collapse">
        <thead>
          <tr className="bg-gradient-to-r from-slate-50 to-slate-100 border-b border-slate-200">
            {groupColumnHeaders.map(({ headerName, id }) => (
              <th
                key={id.toString()}
                className="px-4 py-3.5 text-left text-xs font-semibold text-slate-700 uppercase tracking-wider"
              >
                {headerName}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {!!groupData.length &&
            groupData.map((item, index) => {
              const shareAvailable = item["available_balance"] / item["ltp"];
              const isErrorQty =
                item["shares_qty_with_invested"] > shareAvailable;

              return (
                <tr key={index} className="border-b border-slate-100 hover:bg-slate-50 transition-all duration-150 last:border-b-0">
                  <td className="px-4 py-3">
                    <div className="flex items-center justify-center h-8 w-8 rounded-full bg-slate-100 border border-slate-200">
                      <img
                        src={`images/brokers/${item["broker"]?.toLowerCase()}.png`}
                        width={18}
                        alt={item["broker"]}
                        className="rounded-full"
                      />
                    </div>
                  </td>
                  <td className="px-4 py-3 text-sm font-semibold text-slate-900">
                    {item["client_code"]}
                  </td>
                  <td className="px-4 py-3 text-sm font-medium text-slate-900">
                    <span className="font-semibold">{item["client_formal_name"]}</span>
                  </td>
                  <td className="px-4 py-3 text-sm font-medium text-slate-900">
                    <span className="font-semibold">
                      {currencyFormatter(item["available_balance"])}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-sm font-medium text-slate-900">
                    <span className="font-semibold">
                      {currencyFormatter(item["invested_price_sum"])}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <input
                      className={`w-20 rounded-lg border px-2 py-1.5 text-sm outline-none transition focus:ring-2 ${
                        isErrorQty
                          ? "border-red-400 bg-red-50 focus:border-red-500 focus:ring-red-500/10"
                          : "border-slate-300 bg-white focus:border-emerald-500 focus:ring-emerald-500/10"
                      }`}
                      name="shares_qty_with_invested"
                      onChange={(e) => {
                        if (e.target.value > shareAvailable) {
                          toast.error(
                            "Margin shortage hence trade can't be placed."
                          );
                        }
                        const data = [...groupData];
                        data[index]["shares_qty_with_invested"] =
                          e.target.value;
                        setGroupInputList(data || []);
                      }}
                      value={
                        item["shares_qty_with_invested"] === "NA"
                          ? "-"
                          : item["shares_qty_with_invested"]
                      }
                    />
                  </td>
                </tr>
              );
            })}
        </tbody>
      </table>
    </div>
  );
};

export default CashEquityGroups;

