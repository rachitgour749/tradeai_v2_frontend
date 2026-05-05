import Multiselect from "multiselect-react-dropdown";

import { IconPlus } from "@tabler/icons-react";
import OrderInputCsv from "./OrderInputCsv";

import { useGlobalContext } from "../../../../../context/GlobalContext";
import { useState, useEffect, useMemo, useCallback } from "react";
import { GetOfflineClientAll } from "@services/transactions/transactions.service";

const ClientOrder = ({
  apiBody,
  clients,
  clientInputList,
  setClientInputList,
  setCheckValid,
  checkValid,
  buySell,
  leverageData,
  product,
}) => {
  const {
    singleLtp,
    addDynamicInputs,
    handleFileChange,
    selectedValueSymbol,
    switch_GpCl,
    setswitch_GpCl,
    getClientsIds,
    offlineRowData,
    setOfflineRowData,
    ClientBrokerData1,
    setClientBrokerData1,
    getClientsInvestedMargin,
    clientsData,
    equityQty,
    setEquityQty,
  } = useGlobalContext();
  const [selectedClients, setSelectedClients] = useState([]);
  const [clientOptions, setClientOptions] = useState(clients.current.clients);
  const [options, setOptions] = useState([]);
  const [clientTableListData, setClientTableListData] = useState([]);

  useEffect(() => {
    const list = localStorage.getItem("offlineClient");
    if (list) {
      setOfflineRowData(
        list && list !== "undefined" && list !== "null"
          ? JSON.parse(list)
          : []
      );
    }
  }, []);

  const updatedOfflineClients = useMemo(() => {
    return (
      offlineRowData.map((item) => {
        const { clientCode, ...rest } = item;
        return { ...rest, clientId: clientCode };
      }) || []
    );
  }, [offlineRowData]);

  const handleDeleteOrder = (order) => {
    const array = [];
    const selected = [];
    clients.current.clients.forEach((data) => {
      let found = false;
      order.forEach((cli) => {
        if (data === cli.ClientId) {
          found = true;
        }
      });
      if (!found) {
        array.push(data);
      } else {
        selected.push(data);
      }
    });
    setClientOptions(array);
    setSelectedClients([]);
    clients.current.selectedClients = selected;
  };

  const handleOfflineData1 = async () => {
    try {
      const userId = localStorage.getItem("user_id");
      const list = await GetOfflineClientAll(userId);
      setClientBrokerData1(list?.clients);
    } catch (error) {
      console.error(error);
    }
  };

  const clientsOptionsData = useMemo(() => {
    const allClientsData = [...clientsData, ...updatedOfflineClients];

    const selectedClientIds = Array.isArray(clientInputList)
      ? clientInputList.map((item) =>
          String(item.ClientId).trim().toLowerCase()
        )
      : [];

    const availableClients = allClientsData.filter(
      (client) =>
        !selectedClientIds.includes(
          String(client.clientId).trim().toLowerCase()
        )
    );

    return availableClients.map((client) => ({
      value: client.clientId,
      label: client.clientName
        ? `${client.clientId} (${client.clientName})`
        : client.clientId,
    }));
  }, [clientsData, updatedOfflineClients, clientInputList]);

  useEffect(() => {
    handleOfflineData1();
    (async () => {
      const result = await getClientsInvestedMargin();
      if (Array.isArray(result)) {
        setClientTableListData(result);
      }
    })();
  }, []);

  useEffect(() => {
    setClientOptions(clients.current.clients);
  }, [clients.current.clients]);

  const panelHeightClass = singleLtp
    ? "md:min-h-[calc(100vh-240px)]"
    : "md:min-h-[calc(95vh-260px)]";

  return (
    <>
      <section className="flex w-full flex-grow flex-col bg-white rounded-[8px] border border-slate-400 shadow-sm overflow-hidden">
        <header className="border-b border-slate-200 bg-slate-50 px-3 py-1.5">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setswitch_GpCl("client")}
              className={`rounded-lg px-4 py-2 text-sm font-semibold transition-colors ${
                switch_GpCl === "client"
                  ? "bg-teal-700 text-white"
                  : "text-slate-700 hover:bg-slate-200"
              }`}
            >
              Clients
            </button>
            <button
              type="button"
              onClick={() => setswitch_GpCl("group")}
              className={`rounded-lg px-4 py-2 text-sm font-semibold transition-colors ${
                switch_GpCl === "group"
                  ? "bg-teal-700 text-white"
                  : "text-slate-700 hover:bg-slate-200"
              }`}
            >
              Groups
            </button>
          </div>
        </header>

        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-400 px-4 py-3">
          <div className="flex flex-1 min-w-0 items-center gap-2 mt-[18px]">
            <div className="flex-1 min-w-[200px]">
              <Multiselect
                className="custom-multiSelect w-full"
                isObject={true}
                onKeyPressFn={function noRefCheck() {}}
                onRemove={(item) => {
                  const selectedValuesIds = item.map((item) => item.value);
                  clients.current["selectedClients"] = selectedValuesIds;
                  setSelectedClients(item);
                }}
                onSearch={function noRefCheck() {}}
                selectedValues={selectedClients}
                onSelect={(item) => {
                  const selectedValuesIds = item.map((item) => item.value);

                  clients.current["selectedClients"] = [
                    ...new Set([
                      ...clients.current["selectedClients"],
                      ...selectedValuesIds,
                    ]),
                  ];

                  apiBody.current = {
                    ...apiBody.current,
                    ...{ clients: selectedValuesIds },
                  };
                  setSelectedClients(item);
                }}
                options={clientsOptionsData}
                placeholder="Select clients"
                displayValue="label"
                selectedValueDecorator={(selected, _options) => {
                  return _options?.value;
                }}
              />
            </div>

            <button
              type="button"
              className={`shrink-0 inline-flex items-center justify-center rounded-lg px-3 py-2 text-sm font-semibold text-white transition-colors ${
                clients.current["selectedClients"]?.length == 0
                  ? "cursor-not-allowed bg-slate-400"
                  : "bg-teal-700 hover:bg-teal-800"
              }`}
              disabled={clients.current["selectedClients"]?.length == 0}
              onClick={async () => {
                await getClientsIds();
                addDynamicInputs();
                setSelectedClients([]);
                setCheckValid(!checkValid);
              }}
              title="Add selected clients"
            >
              <IconPlus height={18} width={18} strokeWidth={2} />
            </button>
          </div>

          <div className="flex items-end gap-3 shrink-0">
            <div className="flex flex-col gap-1">
              <label className="text-xs font-semibold text-slate-800 uppercase tracking-wider">
                Total Qty
              </label>
              <input
                type="number"
                className="w-24 rounded-[6px] border border-slate-400 bg-white px-3 py-2 text-sm font-medium text-slate-900 shadow-sm outline-none transition-all hover:border-slate-400 focus:border-emerald-500 focus:ring-2 focus:ring-emerald-500/10"
                onChange={(event) => {
                  setEquityQty(event.target.value);
                }}
              />
            </div>

            <button
              type="button"
              className={`rounded-lg px-4 py-2 text-sm font-semibold shadow-sm transition-all duration-200 ${
                equityQty > 0 && clientInputList?.length
                  ? "bg-emerald-600 text-white hover:bg-emerald-700 hover:shadow-md active:shadow-sm"
                  : "bg-slate-200 text-slate-400 cursor-not-allowed"
              }`}
              disabled={!(equityQty > 0) && !clientInputList}
              onClick={() => {
                if (equityQty > 0 && clientInputList?.length) {
                  setClientInputList((prev) =>
                    prev.map((item) => ({ ...item, Quantity: +equityQty }))
                  );
                }
              }}
            >
              Add
            </button>
          </div>
        </div>

        <main className="flex-1 overflow-auto p-4">
          <OrderInputCsv
            leverageData={leverageData}
            product={product}
            clientInputList={clientInputList}
            setClientInputList={setClientInputList}
            setCheckValid={setCheckValid}
            deleteOrder={(order) => handleDeleteOrder(order)}
            clients={clients}
            clientTableListData={clientTableListData}
          />
        </main>
      </section>
    </>
  );
};

export default ClientOrder;

