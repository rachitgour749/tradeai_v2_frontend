import classes from "../component/options/BasketModel.module.css";
import {
  fullConversionOrderType,
  shortProductType,
} from "../constant/constant";

const labelData = [
  { labelHeader: `Order Side`, value: `BuySell` },
  { labelHeader: `Symbol`, value: `sym` },
  { labelHeader: `Exchange`, value: `Exchange` },
  { labelHeader: `Limit Price`, value: `price` },
  { labelHeader: `SL TriggerPrice`, value: `sl_price` },
  { labelHeader: `Order Type`, value: `orderType` },
  { labelHeader: `Product Type`, value: `productType` },
];

function CustomConfirmationModel({
  submitHandler,
  closeHandler,
  confirmationToggle,
  orderData,
  isDisabledSubmit,
}) {
  if (!confirmationToggle) return null;

  return (
    <div
      className="fixed inset-0 z-[200] flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="order-confirm-title"
    >
      <div
        className="pointer-events-none absolute inset-0 bg-slate-900/40 backdrop-blur-sm"
        aria-hidden
      />
      <div
        className="relative z-10 w-full max-w-lg overflow-hidden rounded-xl border border-slate-200 shadow-xl"
        style={{
          backgroundColor:
            orderData?.BuySell === "B" ? "#F1FBF6" : "#FFF6F6",
        }}
      >
        <div className="max-h-[85vh] overflow-y-auto px-5 py-4">
          <h2
            id="order-confirm-title"
            className="mb-4 text-center text-base font-semibold text-slate-900"
          >
            Confirmation
          </h2>
          <table className={classes.table3}>
            <tbody>
              {labelData.map((item, ind) => {
                const labelValue = orderData[item.value];
                return (
                  <tr key={ind.toString()} className={classes.tr4}>
                    <td className={classes.td4}>
                      <span className={`font-sans text-sm ${classes.BasketModeldata}`}>
                        {item.labelHeader}:
                      </span>
                    </td>
                    <td className={classes.td4}>
                      <span className={`font-sans text-sm ${classes.BasketModeldata}`}>
                        {["B", "S"].includes(labelValue) ? (
                          <span
                            className={
                              labelValue === "B"
                                ? "font-medium text-emerald-700"
                                : "font-medium text-rose-600"
                            }
                          >
                            {labelValue === "B" ? "Buy" : "Sell"}
                          </span>
                        ) : item.value === `productType` ? (
                          shortProductType[labelValue]
                        ) : item.value === `orderType` ? (
                          fullConversionOrderType[labelValue]
                        ) : (
                          labelValue
                        )}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          <div className="w-full flex justify-between mt-2 px-8">
            <button
              type="button"
              onClick={closeHandler}
              className="border border-red-700 rounded-[5px] text-red-700 px-6 py-1 text-sm font-medium"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={submitHandler}
              disabled={isDisabledSubmit}
              className={`rounded-[5px] px-6 py-1 text-sm font-medium text-white disabled:cursor-not-allowed disabled:opacity-60 ${
                isDisabledSubmit ? "bg-slate-400" : "bg-teal-700 hover:bg-teal-800"
              }`}
            >
              Place Order
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default CustomConfirmationModel;

