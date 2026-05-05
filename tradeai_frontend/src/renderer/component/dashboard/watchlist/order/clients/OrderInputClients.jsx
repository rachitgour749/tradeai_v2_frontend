import { IconTrash } from "@tabler/icons-react";

const OrderInputClients = ({
  clientInputList,
  setClientInputList,
  csvUploadStatus,
}) => {
  const price = 100;

  

  //update function, when a particular cell is changed
  const handleInputChange = (e, index) => {
    const { name, value } = e.target;
    

    const list = [...clientInputList];
    list[index][name] = value;
    setClientInputList(list || []);
  };

  //to delete a row
  const removeOrder = (index) => {
    setClientInputList((prevClientInputList) =>
      prevClientInputList.filter((value, i) => i != index)
    );
  };

  //to check order status with respect to margin and quantity for csv file
  const checkOrderStaus = (index) => {
    const qty = clientInputList[index]["Quantity"];
    const margin = clientInputList[index]["CashMargin"];
    if (qty == 0) {
      return "fill Qty";
    } else if (qty * price > margin) {
      return "Invalid Qty";
    } else {
      return "Executable";
    }
  };

  //to make column dynamic

  return (
    <>
      <div className="w-full overflow-x-auto">
      <table className="min-w-full border-collapse text-sm">
        <thead>
          <tr>
            <th className="border border-slate-200 px-3 py-2 text-left">Broker</th>
            <th className="border border-slate-200 px-3 py-2 text-left">Client ID</th>
            <th className="border border-slate-200 px-3 py-2 text-left">Quantity</th>
            <th className="border border-slate-200 px-3 py-2 text-left">Margin</th>
            <th className="border border-slate-200 px-3 py-2 text-left">Status</th>
            <th className="border border-slate-200 px-3 py-2 text-left">Actions</th>
          </tr>
        </thead>
        <tbody>
          {clientInputList &&
            clientInputList.map((item, index) => {
              return (
                <tr key={index}>
                  <td className="border border-slate-200 px-3 py-2">
                    <img
                      src={`images/brokers/${item["Broker"].toLowerCase()}.png`}
                      width={20}
                      alt={item["Broker"]}
                    />
                  </td>
                  <td className="border border-slate-200 px-3 py-2">
                    {item["ClientId"]}
                  </td>
                  <td className="border border-slate-200 px-3 py-2">
                    <input
                      className="w-full rounded border border-slate-300 px-2 py-1 outline-none focus:border-teal-700 focus:ring-1 focus:ring-teal-700/20"
                      defaultValue={item["Quantity"]}
                      name="Quantity"
                      onBlur={(e) => handleInputChange(e, index)}
                    />
                  </td>
                  <td className="border border-slate-200 px-3 py-2">
                    <input
                      className="w-full rounded border border-slate-300 px-2 py-1 outline-none focus:border-teal-700 focus:ring-1 focus:ring-teal-700/20"
                      defaultValue={item["CashMargin"]}
                      name="CashMargin"
                      onBlur={(e) => handleInputChange(e, index)}
                    />
                  </td>

                  <td className="border border-slate-200 px-3 py-2">
                    <span>{checkOrderStaus(index)}</span>
                  </td>
                  <td className="border border-slate-200 px-3 py-2">
                    <button
                      type="button"
                      className="inline-flex h-8 w-8 items-center justify-center rounded-full bg-red-500 text-white hover:bg-red-600"
                      onClick={() => removeOrder(index)}
                    >
                      <IconTrash height={20} width={20} color={"#fff"} strokeWidth={2} />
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

export default OrderInputClients;

