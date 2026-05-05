import { IconTrash } from "@tabler/icons-react";
import { CheckCircle2, XCircle, Trash2 } from "lucide-react";
import { useGlobalContext } from "../../../../../context/GlobalContext";
import { currencyFormatter } from "../../../../../helpers";
import { formatNumber } from "../../../dashboardTables/helpers";

const clientColumnHeader = [
  {
    id: 1,
    headerName: "Broker",
  },
  {
    id: 2,
    headerName: "Client ID",
  },
  {
    id: 3,
    headerName: "Quantity",
  },
  {
    id: 4,
    headerName: "Cash Available",
  },
  {
    id: 5,
    headerName: "Margin",
  },
  {
    id: 6,
    headerName: "Required Margin",
  },
  {
    id: 7,
    headerName: "Status",
  },
  {
    id: 8,
    headerName: "Actions",
  },
];

const OrderInputCsv = ({
  clientInputList,
  setClientInputList,
  csvUploadStatus,
  setCheckValid,
  deleteOrder,
  clientTableListData,
  clients,
  leverageData,
  product
}) => {
  const { singleLtp } = useGlobalContext();
  //update function, when a particular cell is changed
  const handleInputChange = (e, index) => {
    const { name, value } = e.target;

    const list = [...clientInputList];
    // list[index][name] = value;
    let isnum = /^\d+$/.test(value);
    if (isnum) {
      if (parseInt(value) >= 0) {
        list[index][name] = parseInt(value);
      } else {
        list[index][name] = "";
      }
    } else {
      list[index][name] = "";
    }
    setClientInputList(list || []);
    setCheckValid((checkValid) => !checkValid);
  };

  //to delete a row
  const removeOrder = (index) => {
    setClientInputList((prevClientInputList) =>
      prevClientInputList.filter((value, i) => i != index)
    );
    const order = clientInputList.filter((value, i) => i != index);
    deleteOrder(order);
    // setCheckValid((checkValid) => !checkValid);
  };

  const checkOrderStaus = (index) => {
    const price = singleLtp
      ? Number(singleLtp)
      : 1;
    const qty = clientInputList[index]["Quantity"];
    const margin = clientInputList[index]["CashMargin"];
    if (qty == 0) {
      return <XCircle className="h-5 w-5 text-red-500" strokeWidth={2} />;
    } else if (qty * price > margin) {
      return <XCircle className="h-5 w-5 text-red-500" strokeWidth={2} />;
    } else {
      return <CheckCircle2 className="h-5 w-5 text-emerald-500" strokeWidth={2} />;
    }
  };

  return (
    <>
      <div className="w-full overflow-x-auto rounded-lg border border-slate-200">
        <table className="w-full border-collapse">
          <thead>
            <tr className="bg-gradient-to-r from-slate-50 to-slate-100 border-b border-slate-200">
              {clientColumnHeader.map(({ id, headerName }, ind) => {
                return (
                  <th
                    className="px-4 py-3.5 text-left text-xs font-semibold text-slate-700 uppercase tracking-wider"
                    key={id.toString()}
                  >
                    {headerName}
                  </th>
                );
              })}
            </tr>
          </thead>
          <tbody>
            {clientInputList &&
              clientInputList.map((item, index) => {
                const marginData =
                  item?.CashMargin === "NA"
                    ? "-"
                    : currencyFormatter(item["CashMargin"], 2);
                let requriedMargin =
                  singleLtp === null ? "" : singleLtp * item["Quantity"];

                const requiredMarginValue =
                  product !== "MTF" ? requriedMargin : typeof requriedMargin === "number" && typeof leverageData?.finalmargin === "number"
                    ? (requriedMargin * leverageData.finalmargin) / 100
                    : null;

                const formatRequiredMargin =
                  requiredMarginValue && requiredMarginValue > 0
                    ? formatNumber(requiredMarginValue)
                    : "-";

                const clientCashAvalData = clientTableListData.find(
                  (elem) => elem.client_code === item.ClientId
                ) || { available_balance: "-" };

                return (
                  <tr key={index} className="border-b border-slate-100 hover:bg-slate-50 transition-all duration-150 last:border-b-0">
                    <td className="px-4 py-3">
                      <div className="flex items-center justify-center h-8 w-8 rounded-full bg-slate-100 border border-slate-200">
                        <img
                          src={`images/brokers/${item[
                            "Broker"
                          ].toLowerCase()}.png`}
                          width={18}
                          alt={item["Broker"]}
                          className="rounded-full"
                        />
                      </div>
                    </td>
                    <td className="px-4 py-3 text-sm font-semibold text-slate-900">
                      {item["ClientId"]}
                    </td>
                    <td className="px-4 py-3">
                      <input
                        className="w-20 rounded-lg border border-slate-300 bg-white px-2 py-1.5 text-sm outline-none transition focus:border-teal-700 focus:ring-1 focus:ring-teal-700/20"
                        value={
                          item["Quantity"] && +item["Quantity"] <= 0
                            ? 0
                            : item["Quantity"]
                        }
                        name="Quantity"
                        onChange={(e) => handleInputChange(e, index)}
                      />
                    </td>
                    <td className="px-4 py-3 text-sm text-slate-700">
                      {clientCashAvalData?.available_balance === "-"
                        ? clientCashAvalData?.available_balance
                        : currencyFormatter(
                          clientCashAvalData?.available_balance
                        )}
                    </td>
                    <td className="px-4 py-3 text-sm font-medium text-slate-900">
                      {marginData}
                    </td>
                    <td className="px-4 py-3 text-sm font-semibold text-slate-900">
                      {formatRequiredMargin}
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex items-center justify-center">
                        {checkOrderStaus(index)}
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      <button
                        type="button"
                        className="inline-flex items-center justify-center h-9 w-9 rounded-lg bg-red-50 text-red-600 hover:bg-red-100 transition-colors"
                        onClick={() => removeOrder(index)}
                        title="Delete order"
                      >
                        <Trash2 height={18} width={18} strokeWidth={2} />
                      </button>
                    </td>
                  </tr>
                );
              })}
          </tbody>
        </table>
      </div>
    </>
  );
};

export default OrderInputCsv;

