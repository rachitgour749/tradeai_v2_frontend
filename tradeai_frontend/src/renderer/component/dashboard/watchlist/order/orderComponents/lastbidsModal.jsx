import { useGlobalContext } from "../../../../../context/GlobalContext";

export default function LastBids(props) {
  const { selectedValueSymbol } = useGlobalContext();
  const handler = () => {
    if (!selectedValueSymbol ) {
      props.setToggle(true);
    }
  };
  const closeModalHandler = () => {
    props.setToggle(false);
  };
  const columns = [
    { key: "sno", label: "sno" },
    { key: "BIDQTY", label: "BIDQTY" },
    { key: "Bidrate", label: "Bidrate" },
    { key: "AskQTY", label: "AskQTY" },
    { key: "Askrate", label: "Askrate" },
  ];
  const data = [
    { key: 1, sno: 1, BIDQTY: 500, Bidrate: 40, AskQTY: 500, Askrate: 40 },
    { key: 2, sno: 2, BIDQTY: 1000, Bidrate: 10, AskQTY: 1000, Askrate: 10 },
    { key: 3, sno: 3, BIDQTY: 50, Bidrate: 70, AskQTY: 50, Askrate: 60 },
    { key: 4, sno: 4, BIDQTY: 3000, Bidrate: 20, AskQTY: 3000, Askrate: 2900 },
    { key: 5, sno: 5, BIDQTY: 400, Bidrate: 100, AskQTY: 400, Askrate: 550 },
  ];
  const totalQuantity = (data) => {
    let sum = 0;
    for (const item of data) {
      sum += item.BIDQTY;
    }
    return sum;
  };
  const totalRate = (data) => {
    let sum = 0;
    for (const item of data) {
      sum += item.Bidrate;
    }
    return sum;
  };
  const resultTable = [
    {
      key: 6,
      sno: "Total",
      BIDQTY: totalQuantity(data),
      Bidrate: totalRate(data),
      AskQTY: totalQuantity(data),
      Askrate: totalRate(data),
    },
  ];
  data.push(resultTable[0]);
  

  return (
    <div>
      <button type="button" onClick={handler}>
        <span
          className={`text-sm font-medium ${
            selectedValueSymbol !== "Symbol" ? "text-teal-700" : "text-slate-400"
          }`}
        >
          Last Bid/Ask History
        </span>
      </button>
      {props.toggle && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
          <div className="w-full max-w-2xl rounded-xl border border-slate-200 bg-white p-5 shadow-xl">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="text-lg font-semibold text-slate-900">{props.symbol}</h3>
              <button
                type="button"
                onClick={closeModalHandler}
                className="rounded px-2 py-1 text-slate-500 hover:bg-slate-100"
                aria-label="Close"
              >
                x
              </button>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-sm">
                <thead>
                  <tr className="bg-slate-100 text-slate-700">
                    {columns.map((column) => (
                      <th key={column.key} className="border border-slate-200 px-3 py-2 text-left">
                        {column.label}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.map((item) => (
                    <tr key={item.key} className="text-slate-700">
                      {columns.map((column) => (
                        <td key={column.key} className="border border-slate-200 px-3 py-2">
                          {item[column.key]}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

