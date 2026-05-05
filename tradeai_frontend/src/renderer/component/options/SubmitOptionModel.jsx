import classes from "../../component/options/BasketModel.module.css";
const SubmitOptionModel = ({
  modelOption,
  setModelOption,
  bankdata,
  dataItem,
  BuyData,
  ProductType,
  handleSubmit,
  processRef,
}) => {
  const closeHandler = () => {
    setModelOption(false);
  };

  const orderType = () => {
    if (dataItem.sl_price > 0 && dataItem.price > 0) {
      return "STOPLIMIT";
    } else if (dataItem.sl_price == 0 && dataItem.price > 0) {
      return "LIMIT";
    } else if (dataItem.sl_price > 0 && dataItem.price == 0) {
      return "STOPMARKET";
    } else {
      return "MARKET";
    }
  };

  if (!modelOption) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
      <div
        className="w-full max-w-md rounded-xl border border-slate-200 p-5 shadow-xl"
        style={{ backgroundColor: BuyData === "Buy" ? "#F1FBF6" : "#FFF6F6" }}
      >
        <div className="flex justify-center">
          <h5 className="text-lg font-semibold text-slate-900">Confirmation</h5>
        </div>
        <div className="mt-2">
          <div>
              <p className={classes.BasketModeldata}>{bankdata}</p>
              <table className={classes.table3}>
                <tr className={classes.tr4}>
                  <td className={classes.td4}>
                    <span className={classes.BasketModeldata}>Order Side:</span>
                  </td>
                  <td className={classes.td4}>
                    <span className={classes.BasketModeldata}>
                      <span
                        style={{ color: BuyData !== "Buy" ? "red" : "green" }}
                      >
                        {BuyData === "Buy" ? "Buy" : "Sell"}
                      </span>
                    </span>
                  </td>
                </tr>
                <tr className={classes.tr4}>
                  <td className={classes.td4}>
                    <span className={classes.BasketModeldata}>Exchange:</span>
                  </td>
                  <td className={classes.td4}>
                    <span className={classes.BasketModeldata}>{dataItem?.exch}</span>
                  </td>
                </tr>
                <tr className={classes.tr4}>
                  <td className={classes.td4}>
                    <span className={classes.BasketModeldata}>Limit Price:</span>
                  </td>
                  <td className={classes.td4}>
                    <span className={classes.BasketModeldata}>{dataItem?.price}</span>
                  </td>
                </tr>
                <tr className={classes.tr4}>
                  <td className={classes.td4}>
                    <span className={classes.BasketModeldata}>SL TriggerPrice:</span>
                  </td>
                  <td className={classes.td4}>
                    <span className={classes.BasketModeldata}>{dataItem?.sl_price}</span>
                  </td>
                </tr>
                {/* <tr className={classes.tr4}>
                  <td className={classes.td4}>
                    <Text
                      h4
                      size={"$md"}
                      css={{ fontFamily: "$sans" }}
                      className={classes.BasketModeldata}
                    >
                      Exchange:
                    </Text>
                  </td>
                  <td className={classes.td4}>
                    <Text
                      h4
                      size={"$md"}
                      css={{ fontFamily: "$sans" }}
                      className={classes.BasketModeldata}
                    >
                      {dataItem?.exch}
                    </Text>
                  </td>
                </tr> */}
                <tr className={classes.tr4}>
                  <td className={classes.td4}>
                    <span className={classes.BasketModeldata}>Product Type:</span>
                  </td>
                  <td className={classes.td4}>
                    <span className={classes.BasketModeldata}>
                      {ProductType == "NRML" ? "DELIVERY" : "INTRADAY"}
                    </span>
                  </td>
                </tr>

                <tr className={classes.tr4}>
                  <td className={classes.td4}>
                    <span className={classes.BasketModeldata}>Order Type:</span>
                  </td>
                  <td className={classes.td4}>
                    <span className={classes.BasketModeldata}>{orderType()}</span>
                  </td>
                </tr>
              </table>
          </div>
        </div>
          <div className={classes.SqaureCss}>
            <button
              type="button"
              onClick={closeHandler}
              style={{ padding: "0px 35px" }}
              className="secondary-button border-radius-8 px-4 py-2 text-sm font-medium"
            >
              Cancel
            </button>
            <button
              type="button"
              className={`${
                processRef.current ? "disable-button" : "primary-button"
              } border-radius-8 px-4 py-2 text-sm font-medium`}
              disabled={processRef.current}
              style={{ width: "7rem" }}
              onClick={() => {
                handleSubmit();
              }}
            >
              Place Order
            </button>
          </div>
      </div>
    </div>
  );
};

export default SubmitOptionModel;

