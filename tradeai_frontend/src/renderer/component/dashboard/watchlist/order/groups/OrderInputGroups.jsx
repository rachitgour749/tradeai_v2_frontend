import { CheckCircle2, XCircle } from "lucide-react";

const OrderInputGroups = ({
  groupInputList,
  setGroupInputList,
  Ltp,
  lotSize,
  currentData,
}) => {
  const handleInputChange = (e, index) => {
    const { value } = e.target;

    setGroupInputList((prevList) =>
      prevList.map((item, ind) =>
        ind === index ? { ...item, Quantity: value } : item
      )
    );
  };

  const checkOrderStatus = (index, stockData, requiredMargin) => {
    const margin = groupInputList[index]["CashMargin"];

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
      return <CheckCircle2 className="h-5 w-5 text-emerald-500" strokeWidth={2} />;
    else return <XCircle className="h-5 w-5 text-red-500" strokeWidth={2} />;
  };

  const requiredMarginFormat = (obj, item) => {
    if (
      !obj ||
      !Object.keys(obj).length ||
      Ltp === undefined ||
      currentData?.ltp === 0
    )
      return 0;

    return currentData?.orderSide === "Sell"
      ? "-"
      : +currentData?.ltp * item["Quantity"] * +currentData?.lotSize;
  };

  return (
    <div className="w-full overflow-x-auto rounded-lg border border-slate-200">
      <table className="w-full border-collapse">
        <thead>
          <tr className="bg-gradient-to-r from-slate-50 to-slate-100 border-b border-slate-200">
            <th className="px-4 py-3.5 text-left text-xs font-semibold text-slate-700 uppercase tracking-wider">
              Broker
            </th>
            <th className="px-4 py-3.5 text-left text-xs font-semibold text-slate-700 uppercase tracking-wider">
              Client Id
            </th>
            <th className="px-4 py-3.5 text-left text-xs font-semibold text-slate-700 uppercase tracking-wider">
              No. of Lots
            </th>
            <th className="px-4 py-3.5 text-left text-xs font-semibold text-slate-700 uppercase tracking-wider">
              Margin
            </th>
            <th className="px-4 py-3.5 text-left text-xs font-semibold text-slate-700 uppercase tracking-wider">
              Required Margin
            </th>
            <th className="px-4 py-3.5 text-left text-xs font-semibold text-slate-700 uppercase tracking-wider">
              Status
            </th>
          </tr>
        </thead>
        <tbody>
          {groupInputList &&
            groupInputList.map((item, index) => {
              const requiredMargin = requiredMarginFormat(currentData, item);

              return (
                <tr key={index} className="border-b border-slate-100 hover:bg-slate-50 transition-all duration-150 last:border-b-0">
                  <td className="px-4 py-3">
                    <div className="flex items-center justify-center h-8 w-8 rounded-full bg-slate-100 border border-slate-200">
                      <img
                        src={`images/brokers/${item["Broker"].toLowerCase()}.png`}
                        width={18}
                        alt={item["Broker"]}
                        className="rounded-full"
                      />
                    </div>
                  </td>
                  <td className="px-4 py-3 text-sm font-semibold text-slate-900">{item["ClientId"]}</td>
                  <td className="px-4 py-3">
                    <input
                      className="w-20 rounded-lg border border-slate-300 bg-white px-2 py-1.5 text-sm outline-none transition focus:border-emerald-500 focus:ring-2 focus:ring-emerald-500/10"
                      value={
                        item["Quantity"] && +item["Quantity"] <= 0
                          ? 0
                          : item["Quantity"]
                      }
                      name="Quantity"
                      onChange={(e) => handleInputChange(e, index)}
                    />
                  </td>
                  <td className="px-4 py-3 text-sm font-medium text-slate-900">
                    <span className="font-semibold">{item["CashMargin"]}</span>
                  </td>
                  <td className="px-4 py-3 text-sm font-semibold text-slate-900">
                    <span>
                      {requiredMargin === "-"
                        ? requiredMargin
                        : requiredMargin?.toFixed(2)}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center justify-center">
                      {checkOrderStatus(index, currentData, requiredMargin)}
                    </div>
                  </td>
                </tr>
              );
            })}
        </tbody>
      </table>
    </div>
  );
};

export default OrderInputGroups;

