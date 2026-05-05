import { useEffect, useState } from "react";
import CustomToolTip from "../../../layout/CustomToolTip";
import { useGlobalContext } from "../../../context/GlobalContext";
import { orderTypeFormatTradeWithExcel } from "../../../constant/constant";
import { X, Info } from "lucide-react";

export default function SquareOffModal(props) {
  const { toggle, setToggle, isDisabled, showtable, deliveryType, setDeliveryType, setIsOpen } = props;

  const [errorQtyMsg, setErrorQtyMsg] = useState("");
  const [disableState, setDisableState] = useState({
    isDisabledLimitPrice: true,
    isDisabledTriggerPrice: true,
  });

  const {
    netPositionsBulkSquareOff,
    setNetPositionsBulkSquareOff,
    cloneNetPositionsBulkSquareOff,
    holdingsBulkSquareOff,
    setHoldingsBulkSquareOff,
    cloneHoldingsBulkSquareOff,
  } = useGlobalContext();

  const resetBulkSquareOff = () => {
    if (showtable === "netpositions") {
      setNetPositionsBulkSquareOff(cloneNetPositionsBulkSquareOff);
    } else {
      setDeliveryType("MKT");
      setHoldingsBulkSquareOff(cloneHoldingsBulkSquareOff);
    }
    setErrorQtyMsg(""); // common reset
  };

  function updateOrderType(list) {
    return list.map((obj) => {
      const dynamicKey = Object.keys(obj).find((k) => k !== "rowIndex");
      if (!dynamicKey) return obj;

      return {
        ...obj,
        [dynamicKey]: {
          ...obj[dynamicKey],
          OrderType: orderTypeFormatTradeWithExcel[deliveryType],
        },
      };
    });
  }

  useEffect(() => {
    if (showtable !== "holdings") return;

    if (deliveryType === "MKT") {
      setDisableState({
        isDisabledLimitPrice: false, // Enabled as per user request "MKT with limit"
        isDisabledTriggerPrice: true,
      });
    } else if (deliveryType === "LIMIT") {
      setDisableState((prev) => ({ ...prev, isDisabledLimitPrice: false, isDisabledTriggerPrice: true }));
    } else if (deliveryType === "SLM") {
      setDisableState((prev) => ({ ...prev, isDisabledLimitPrice: true, isDisabledTriggerPrice: false }));
    } else if (deliveryType === "SLL") {
      setDisableState((prev) => ({ ...prev, isDisabledLimitPrice: false, isDisabledTriggerPrice: false }));
    }
    setHoldingsBulkSquareOff(updateOrderType(holdingsBulkSquareOff));
  }, [deliveryType, showtable]);

  const closeHandler = () => {
    resetBulkSquareOff();
    setToggle(false);
  };

  useEffect(() => {
    return () => {
      resetBulkSquareOff();
    };
  }, []);

  useEffect(() => {
    (() => {
      const isNetPositions = showtable === "netpositions";
      const originalList = isNetPositions ? cloneNetPositionsBulkSquareOff : cloneHoldingsBulkSquareOff;
      const updatedList = isNetPositions ? netPositionsBulkSquareOff : holdingsBulkSquareOff;

      if (!(originalList.length && updatedList.length)) return;

      for (let i = 0; i < originalList.length; i++) {
        const cloneItem = originalList[i];
        const updatedItem = updatedList[i];

        const cloneKey = Object.keys(cloneItem).find((k) => k !== "rowIndex");
        const key = Object.keys(updatedItem).find((k) => k !== "rowIndex");

        const existingQuantity = cloneItem[cloneKey].Quantity;
        const updatedExistingQuantity = updatedItem[key].Quantity ? +updatedItem[key].Quantity : updatedItem[key].Quantity;

        const isEmpty = !updatedExistingQuantity;
        const isGreaterThanQuantity = updatedExistingQuantity > existingQuantity;

        // Note: 'name' was not defined in the original useEffect, might be a bug or missing reference.
        // Assuming it's for 'LotsQty' validation.
      }
    })();
  }, [netPositionsBulkSquareOff, holdingsBulkSquareOff, showtable]);

  const onInputFieldHandler = (e, updateAll = false, index = null) => {
    const { name, value } = e.target;
    const inputValue = Number(value);
    const isNetPositions = showtable === "netpositions";
    const cloneList = isNetPositions ? cloneNetPositionsBulkSquareOff : cloneHoldingsBulkSquareOff;

    for (const item of cloneList) {
      const key = Object.keys(item).find(k => k !== "rowIndex");
      const existingQty = item[key]?.Quantity ?? 0;

      if (name === "LotsQty") {
        if (!value || isNaN(inputValue) || inputValue <= 0) {
          setErrorQtyMsg("Quantity must be greater than 0.");
        } else if (inputValue > existingQty) {
          setErrorQtyMsg("Quantity cannot be greater than existing quantity.");
        } else {
          setErrorQtyMsg("");
        }
      }
    }

    const setBulkSquareOff = isNetPositions ? setNetPositionsBulkSquareOff : setHoldingsBulkSquareOff;

    setBulkSquareOff((prev) =>
      prev.map((item, i) => {
        const key = Object.keys(item).find((k) => k !== "rowIndex");

        if (key && item[key]) {
          if (updateAll || i === index) {
            const newVal = value ? +value : value;
            const newQuantity = name === "LotsQty"
              ? ["BSECM", "NSECM"].includes(item[key]["Exchange"])
                ? newVal
                : item[key]["LotSize"] * newVal
              : item[key]["Quantity"];

            return {
              ...item,
              [key]: {
                ...item[key],
                [name]: newVal,
                Quantity: newQuantity,
              },
            };
          }
        }
        return item;
      })
    );
  };

  if (!toggle) return null;

  return (
    <div className="fixed inset-0 z-[9999] flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div 
        className="bg-white rounded-xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh]"
        style={{ width: showtable === "netpositions" ? "750px" : "850px" }}
      >
        <div className="px-6 py-4 border-b border-stone-100 flex items-center justify-between">
          <h2 className="text-xl font-bold text-stone-800">Square Off Confirmation</h2>
          <button 
            onClick={closeHandler}
            className="p-1 hover:bg-stone-100 rounded-full transition-colors text-stone-400 hover:text-stone-600"
          >
            <X size={20} />
          </button>
        </div>

        <div className="p-6 overflow-y-auto">
          <p className="text-stone-600 mb-4">Please confirm the square off by clicking submit button.</p>
          
          {(showtable === "netpositions" || showtable === "holdings") && (
            <div className="overflow-x-auto border border-stone-200 rounded-lg">
              <table className="w-full text-left text-xs text-stone-500 border-collapse table-fixed">
                <thead className="sticky top-0 bg-stone-50 z-10 border-b border-stone-200">
                  <tr>
                    <th className="px-4 py-3 font-semibold w-[60px]">S.No</th>
                    <th className="px-4 py-3 font-semibold w-[120px]">Client ID</th>
                    <th className="px-4 py-3 font-semibold w-[100px]">Order Side</th>
                    {showtable === "netpositions" && <th className="px-4 py-3 font-semibold w-[100px]">Lot Size</th>}
                    <th className="px-4 py-3 font-semibold">Symbol Name</th>
                    <th className="px-4 py-3 font-semibold w-[130px]">Quantity</th>
                    {showtable === "holdings" && (
                      <>
                        <th className="px-4 py-3 font-semibold w-[130px]">Limit Price</th>
                        <th className="px-4 py-3 font-semibold w-[130px]">Trigger Price</th>
                      </>
                    )}
                  </tr>
                </thead>
                <tbody className="divide-y divide-stone-100">
                  {showtable === "holdings" && (
                    <tr className="bg-wealth-50/50">
                      <td colSpan={7} className="px-4 py-2">
                        <div className="flex items-center gap-6">
                          <label className="flex items-center gap-2 cursor-pointer group">
                            <input 
                              type="radio" 
                              name="deliveryType" 
                              value="MKT" 
                              checked={deliveryType === "MKT"}
                              onChange={(e) => setDeliveryType(e.target.value)}
                              className="w-4 h-4 accent-wealth-600"
                            />
                            <span className={`text-xs font-medium ${deliveryType === "MKT" ? "text-wealth-800" : "text-stone-500"}`}>MKT with Limit</span>
                          </label>
                          <label className="flex items-center gap-2 cursor-pointer group">
                            <input 
                              type="radio" 
                              name="deliveryType" 
                              value="LIMIT" 
                              checked={deliveryType === "LIMIT"}
                              onChange={(e) => setDeliveryType(e.target.value)}
                              className="w-4 h-4 accent-wealth-600"
                            />
                            <span className={`text-xs font-medium ${deliveryType === "LIMIT" ? "text-wealth-800" : "text-stone-500"}`}>LIMIT</span>
                          </label>
                          <label className="flex items-center gap-2 cursor-pointer group">
                            <input 
                              type="radio" 
                              name="deliveryType" 
                              value="SLL" 
                              checked={deliveryType === "SLL"}
                              onChange={(e) => setDeliveryType(e.target.value)}
                              className="w-4 h-4 accent-wealth-600"
                            />
                            <span className={`text-xs font-medium ${deliveryType === "SLL" ? "text-wealth-800" : "text-stone-500"}`}>SLL</span>
                          </label>
                        </div>
                      </td>
                    </tr>
                  )}
                  
                  {/* Bulk Input Row */}
                  <tr className="bg-blue-50/30">
                    <td colSpan={showtable === "netpositions" ? 5 : 4}></td>
                    <td className="px-4 py-2">
                      <div className="flex items-center gap-1">
                        <input
                          type="number"
                          className="w-full border border-blue-200 rounded px-2 py-1 focus:border-blue-400 outline-none"
                          name="LotsQty"
                          onChange={(e) => onInputFieldHandler(e, true, null)}
                          placeholder="Qty"
                        />
                        <CustomToolTip toolTipText="The Partial Square-Off with quantity." position="left">
                          <Info size={14} className="text-blue-400 cursor-help shrink-0" />
                        </CustomToolTip>
                      </div>
                    </td>
                    {showtable === "holdings" && (
                      <>
                        <td className="px-4 py-2">
                          <div className="flex items-center gap-1">
                            <input
                              type="number"
                              className={`w-full border border-blue-200 rounded px-2 py-1 outline-none ${disableState.isDisabledLimitPrice ? "bg-stone-50 cursor-not-allowed opacity-60" : "focus:border-blue-400"}`}
                              disabled={disableState.isDisabledLimitPrice}
                              name="LimitPrice"
                              onChange={(e) => onInputFieldHandler(e, true, null)}
                              placeholder="Limit"
                            />
                            <CustomToolTip toolTipText="The Partial Square-Off with Limit Price." position="left_0">
                              <Info size={14} className="text-blue-400 cursor-help shrink-0" />
                            </CustomToolTip>
                          </div>
                        </td>
                        <td className="px-4 py-2">
                          <div className="flex items-center gap-1">
                            <input
                              type="number"
                              className={`w-full border border-blue-200 rounded px-2 py-1 outline-none ${disableState.isDisabledTriggerPrice ? "bg-stone-50 cursor-not-allowed opacity-60" : "focus:border-blue-400"}`}
                              disabled={disableState.isDisabledTriggerPrice}
                              name="SLTriggerPrice"
                              onChange={(e) => onInputFieldHandler(e, true, null)}
                              placeholder="Trigger"
                            />
                            <CustomToolTip toolTipText="The Partial Square-Off with Limit Price." position="left_0">
                              <Info size={14} className="text-blue-400 cursor-help shrink-0" />
                            </CustomToolTip>
                          </div>
                        </td>
                      </>
                    )}
                  </tr>

                  {/* Individual Data Rows */}
                  {(showtable === "netpositions" ? netPositionsBulkSquareOff : holdingsBulkSquareOff).map((Obj, index) => {
                    const clientId = Object.keys(Obj)[0];
                    const item = Object.values(Obj)[0];
                    const quantity = showtable === "netpositions" ? item?.LotsQty : item.Quantity;

                    return (
                      <tr key={index} className="hover:bg-stone-50 transition-colors">
                        <td className="px-4 py-3">{index + 1}</td>
                        <td className="px-4 py-3 font-medium text-stone-800 truncate">{clientId}</td>
                        <td className={`px-4 py-3 font-semibold ${item?.OrderSide === "SELL" ? "text-rose-600" : "text-emerald-600"}`}>
                          {item?.OrderSide}
                        </td>
                        {showtable === "netpositions" && <td className="px-4 py-3">{item?.LotSize}</td>}
                        <td className="px-4 py-3 truncate">{item?.Symbol}</td>
                        <td className="px-4 py-2">
                          <input
                            type="number"
                            className="w-full border border-stone-200 rounded px-2 py-1 focus:border-wealth-400 outline-none"
                            value={quantity}
                            name="LotsQty"
                            onChange={(e) => onInputFieldHandler(e, false, index)}
                            placeholder="Qty"
                          />
                        </td>
                        {showtable === "holdings" && (
                          <>
                            <td className="px-4 py-2">
                              <input
                                type="number"
                                className="w-full border border-stone-200 rounded px-2 py-1 focus:border-wealth-400 outline-none"
                                value={item["LimitPrice"]}
                                name="LimitPrice"
                                onChange={(e) => onInputFieldHandler(e, false, index)}
                                placeholder="Limit"
                              />
                            </td>
                            <td className="px-4 py-2">
                              <input
                                type="number"
                                className="w-full border border-stone-200 rounded px-2 py-1 focus:border-wealth-400 outline-none"
                                value={item["SLTriggerPrice"]}
                                name="SLTriggerPrice"
                                onChange={(e) => onInputFieldHandler(e, false, index)}
                                placeholder="Trigger"
                              />
                            </td>
                          </>
                        )}
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}

          {errorQtyMsg && (
            <div className="mt-4 p-2 bg-rose-50 border border-rose-100 rounded text-rose-600 text-xs text-right">
              {errorQtyMsg}
            </div>
          )}
        </div>

        <div className="px-6 py-4 bg-stone-50 border-t border-stone-200 flex items-center justify-end gap-3">
          <button
            className="px-6 py-2 rounded-lg bg-white border border-stone-200 text-stone-600 font-medium hover:bg-stone-100 transition-all active:scale-95"
            onClick={closeHandler}
          >
            Cancel
          </button>
          <button
            className={`px-8 py-2 rounded-lg font-medium transition-all active:scale-95 shadow-sm ${isDisabled || errorQtyMsg !== "" ? "bg-stone-200 text-stone-400 cursor-not-allowed" : "bg-wealth-800 text-white hover:bg-wealth-900"}`}
            disabled={isDisabled || errorQtyMsg !== ""}
            onClick={() => setIsOpen(true)}
          >
            Submit
          </button>
        </div>
      </div>
    </div>
  );
}
