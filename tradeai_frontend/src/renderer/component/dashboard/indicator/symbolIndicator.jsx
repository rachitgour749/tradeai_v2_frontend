import { useGlobalContext } from "../../../context/GlobalContext";
import { TrendingDown, TrendingUp } from "lucide-react";

export default function SymbolIndicator() {
  const {
    niftyPrevClosePrice,
    bankNiftyPrevClosePrice,
    sensexPrevClosePrice,
    crudeOilPrevClosePrice,
    goldPrevClosePrice,
    silverPrevClosePrice,
    shares,
    exchangeLiveDataHandler,
  } = useGlobalContext();

  const symbolConfig = {
    NIFTY: { previousClosePrice: niftyPrevClosePrice },
    BANKNIFTY: { previousClosePrice: bankNiftyPrevClosePrice },
    SENSEX: { previousClosePrice: sensexPrevClosePrice },
    CRUDEOIL: { previousClosePrice: crudeOilPrevClosePrice },
    GOLD: { previousClosePrice: goldPrevClosePrice },
    SILVER: { previousClosePrice: silverPrevClosePrice },
  };

  // const exchangeLiveDataHandler = () => {
  //   if (!exchangeDetails.length) return;

  //   const handleMessage = (msg) => {
  //     if (msg.type == "connectionConfirmation") {
  //       setIsIndexesSubscribed(true);
  //     }
  //   };

  //   if (currentSocketBroker === "MOSWAL") {
  //     liveDataProcess.on("message", handleMessage);
  //   } else if (
  //     currentSocketBroker === "IIFL" ||
  //     currentSocketBroker === "SMC"
  //   ) {
  //     liveDataProcessIIFLSMC.on("message", handleMessage);
  //   }
  // };

  const Symbol = ({ symbolName, percentageChange, ltp, sign, unitChange }) => {
    const isNegative = sign === "-";
    const trendColor = isNegative ? "text-rose-500" : "text-emerald-600";

    return (
      <div className="border border-gray-400 bg-white rounded-[6px] p-1.5 shadow-sm">
        <div className="flex">
          <div>
            <div className="flex-row align-center justify-start gap-1">
              <span className="text-[12px] font-semibold">
                {symbolName}
              </span>
              <div>
                {isNegative ? (
                  <TrendingDown size={12} className="text-rose-500 font-bold" />
                ) : (
                  <TrendingUp size={12} className="text-emerald-600 font-bold" />
                )}
              </div>
            </div>
            <div className="mt-0 min-w-[4vw]">
              <p
                className="text-[13px] font-medium tracking-[0.2px] text-[#2C2C2C] max-[1098px]:text-[9px]"
              >
                {ltp}
              </p>
            </div>
          </div>

          <div className="ml-1 flex flex-col items-end w-[45px]">
            <div className="flex justify-end">
              <p
                className={`text-[12px] font-semibold tracking-[0.2px] max-[1098px]:text-[9px] ${trendColor}`}
              >
                {["GOLD", "SILVER"].includes(symbolName)
                  ? "-"
                  : sign === "-" || isNaN(unitChange)
                    ? ""
                    : "+"}
                {["GOLD", "SILVER"].includes(symbolName) ? "-" : unitChange}
              </p>
            </div>
            <div className="flex justify-end">
              <p
                className={`text-[12px] font-semibold tracking-[0.2px] max-[1098px]:text-[9px] ${trendColor}`}
              >
                {["GOLD", "SILVER"].includes(symbolName)
                  ? "-"
                  : sign === "-" || isNaN(percentageChange)
                    ? ""
                    : "+"}
                {`${["GOLD", "SILVER"].includes(symbolName)
                  ? "-"
                  : isNaN(percentageChange)
                    ? "--"
                    : `${percentageChange}%`
                  }`}
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="flex min-w-[89px]">
      {shares &&
        Object.keys(symbolConfig).map((symbolName) => {
          let { previousClosePrice } = symbolConfig[symbolName];
          let price = parseFloat(shares?.[symbolName]?.Price) || 0;

          const ltp = price.toFixed(2);
          const sign = price - previousClosePrice > 0 ? "+" : "-";

          const percentageChange =
            price == 0 || previousClosePrice === 0 || !previousClosePrice
              ? "--"
              : (((price - previousClosePrice) / price) * 100)?.toFixed(2);

          const unitChange =
            price == 0 || previousClosePrice === 0 || !previousClosePrice
              ? "--"
              : (price - previousClosePrice)?.toFixed(2);

          return (
            <div
              key={symbolName}
              className="mx-1"
              onClick={() => exchangeLiveDataHandler()}
            >
              <Symbol
                symbolName={symbolName}
                ltp={ltp}
                sign={sign}
                unitChange={unitChange}
                percentageChange={percentageChange}
              />
            </div>
          );
        })}
    </div>
  );
}

