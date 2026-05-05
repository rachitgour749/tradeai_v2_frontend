import { useEffect, useMemo, useState } from "react";
import { forOwn } from "lodash";
import { useGlobalContext } from "../context/GlobalContext";
import Select from "react-select";
import { MarginDetail } from "@services/transactions/transactions.service";
import Multiselect from "multiselect-react-dropdown";

import { currencyFormatter } from "../helpers";
import { formatNumber } from "../component/dashboard/dashboardTables/helpers";
import { IconTrash } from "@tabler/icons-react";

const customStyles = {
  menu: (provided) => ({
    ...provided,
    zIndex: "9999",
    overflowY: "visible",
    maxHeight: "none",
  }),
  menuPortal: (provided) => ({
    ...provided,
    zIndex: 9999, // Ensure it's rendered on top of the modal
  }),
  menuList: (provided) => ({
    ...provided,
    maxHeight: "160px",
    overflowY: "auto",
  }),
};

const WebhookClient = ({ selectTab, setSelectTab }) => {
  const {
    getClientsIds,
    clients,
    group_Clients,
    selectedGroup,
    setSelectedGroup,
    addWebHooksGroupsClients,
    groupInputList,
    initialArray,
    setInitialArray,
    InputWebhook,
    setInputWebhook,
    groupInputWebhook,
    setGroupInputWebhook,
    webhookGroupDefaultQuantity,
    setWebhookGroupDefaultQuantity,
    groupClientsData,
    clientsData,
    getClientsInvestedMargin,
  } = useGlobalContext();
  
  const [clientidData, setClientIdData] = useState([]);
  const [marginData, setMarginData] = useState([]);
  const [DulicateClient, setDulicateClient] = useState("");
  const [investedMarginClientsData, setInvestedMarginClientsData] = useState([]);
  const [isClient, setIsClient] = useState(false);

  useEffect(() => {
    setIsClient(true); 
  }, []);

  useEffect(() => {
    getClientsIds();
    (async () => {
      const result = await getClientsInvestedMargin();
      setInvestedMarginClientsData(result);
    })();
  }, []);

  useEffect(() => {
    setGroupInputWebhook((prev) => {
      return prev.map(() => webhookGroupDefaultQuantity);
    });
  }, [webhookGroupDefaultQuantity]);

  const [selectedOption, setSelectedOption] = useState(null);

  const handleSelectChange = (selected) => {
    setSelectedOption(selected);
  };

  useEffect(() => {
    if (selectedOption) {
      setDulicateClient((prevArray) => [...prevArray, selectedOption]);
    }
  }, [selectedOption]);

  useEffect(() => {
    if (selectedOption?.value !== DulicateClient[0]?.client_id) {
      setInitialArray((prevArray) => {
        const updatedData = [...prevArray, selectedOption];
        setInputWebhook((prev) =>
          updatedData.length > prev.length ? [...prev, 1] : prev
        );
        return updatedData;
      });
    }
  }, [selectedOption]);

  const clientsOptions = useMemo(() => {
    const selectedClientsWithIds = initialArray.map((item) => item.value);
    return (
      initialArray.length
        ? clientsData.filter(
            (item) => !selectedClientsWithIds.includes(item.clientId)
          )
        : clientsData
    ).map((client) => ({
      value: client.clientId,
      clientName: client.clientName,
      label: `${
        client.clientName
          ? `${client.clientId} (${client.clientName})`
          : `${client.clientId}`
      }`,
      client_id: client.clientId,
      status: "initiated",
    }));
  }, [clientsData, initialArray]);

  const handlerDelete = (id, index) => {
    setInitialArray((prevArray) => {
      const filterData = prevArray.filter((row) => row.value !== id);
      if (!filterData?.length) setSelectedOption({});
      return filterData;
    });
    setInputWebhook((prev) => prev.filter((_, ind) => ind !== index));
    setDulicateClient([]);
  };

  const fetchData = async () => {
    const newClientId = (
      selectTab === false ? initialArray : groupClientsData
    ).map((item) => item.value);
    setClientIdData(newClientId);
    let basketPayload = {
      client_ids: newClientId,
    };
    try {
      const res = await MarginDetail(basketPayload);
      setMarginData(res?.data || []);
    } catch (error) {
      console.error(error);
    }
  };

  useEffect(() => {
    if (initialArray.length || groupClientsData.length) {
      fetchData();
    }
  }, [initialArray, groupClientsData]);

  const handlenetMarginAvailable = (label) => {
    let netMarginAvailable;
    marginData &&
      marginData?.map((element) => {
        forOwn(element, (value, key) => {
          if (key === label) {
            netMarginAvailable = value.netMarginAvailable;
          }
        });
      });

    return !isNaN(netMarginAvailable)
      ? formatNumber(+netMarginAvailable, 2)
      : null;
  };

  const handlenetBrokerName = (label) => {
    let netMarginAvailable = null; 
    marginData &&
      marginData?.forEach((element) => {
        for (const key in element) {
          if (key === label) {
            netMarginAvailable = element[key].Broker;
            break; 
          }
        }
      });

    return netMarginAvailable;
  };

  return (
    <div className="flex flex-col gap-4 mt-2">
      <div className="flex items-center justify-between gap-4 w-full mb-2">
        <div className="flex-1 min-w-0">
          {selectTab === false ? (
            <div className="w-full">
              <Select
                value={selectedOption}
                onChange={handleSelectChange}
                options={clientsOptions}
                isSearchable={true}
                placeholder="Select Client"
                styles={customStyles}
                menuPortalTarget={isClient ? document.body : null}
                displayValue="label"
                selectedValueDecorator={(selected, _options) => {
                  return _options?.value;
                }}
              />
            </div>
          ) : (
            <div className="flex flex-wrap items-center gap-3 w-full">
              <div className="flex-1 min-w-[200px] bg-white rounded-md z-[50]">
                <Multiselect
                  className="custom-multiselect"
                  isObject={false}
                  onKeyPressFn={function noRefCheck() {}}
                  onRemove={function noRefCheck() {}}
                  onSearch={function noRefCheck() {}}
                  selectedValues={selectedGroup}
                  singleSelect={true}
                  onSelect={(item) => {
                    setSelectedGroup(item);
                  }}
                  options={Object?.keys(group_Clients)}
                  placeholder="Select Group"
                  styles={customStyles}
                />
              </div>
              <div className="w-[100px]">
                <input
                  className="w-full rounded-md border border-stone-300 px-3 py-1.5 text-sm outline-none focus:border-emerald-500"
                  type="number"
                  placeholder="Quantity"
                  value={webhookGroupDefaultQuantity}
                  onChange={(e) => setWebhookGroupDefaultQuantity(e.target.value)}
                />
              </div>
              <button
                type="button"
                className="rounded-md bg-emerald-600 px-5 py-1.5 text-sm font-semibold text-white shadow-sm transition-all hover:bg-emerald-700 disabled:opacity-50 disabled:cursor-not-allowed"
                disabled={!selectedGroup.length || webhookGroupDefaultQuantity <= 0}
                onClick={addWebHooksGroupsClients}
              >
                Add
              </button>
            </div>
          )}
        </div>

        <div className="flex border border-stone-200 rounded-lg overflow-hidden bg-stone-50 shadow-sm w-fit shrink-0">
          <button
            type="button"
            className={`px-5 py-1.5 text-sm font-semibold transition-colors ${
              selectTab === false
                ? "bg-emerald-600 text-white"
                : "text-stone-600 hover:bg-stone-100"
            }`}
            onClick={() => setSelectTab(false)}
          >
            Client
          </button>
          <button
            type="button"
            className={`px-5 py-1.5 text-sm font-semibold transition-colors ${
              selectTab === true
                ? "bg-emerald-600 text-white"
                : "text-stone-600 hover:bg-stone-100"
            }`}
            onClick={() => setSelectTab(true)}
          >
            Group
          </button>
        </div>
      </div>

      <div className="rounded-xl border border-stone-200 bg-white shadow-sm overflow-hidden mt-2">
        <div className="overflow-x-auto max-h-[400px]">
          <table className="w-full text-left text-sm whitespace-nowrap">
            <thead className="bg-stone-100/80 text-stone-600 font-semibold uppercase tracking-wider text-[11px] border-b border-stone-200 sticky top-0 z-10">
              <tr>
                <th className="px-4 py-3">S. No.</th>
                <th className="px-4 py-3">Broker</th>
                <th className="px-4 py-3">Client ID</th>
                <th className="px-4 py-3">Client Name</th>
                <th className="px-4 py-3">Cash Available</th>
                <th className="px-4 py-3">Holdings</th>
                <th className="px-4 py-3">Quantity</th>
                <th className="px-4 py-3">Net Avail. Margin</th>
                {selectTab === false && <th className="px-4 py-3 text-center">Action</th>}
              </tr>
            </thead>
            <tbody className="divide-y divide-stone-200 text-stone-700 font-medium">
              {selectTab === false ? (
                <>
                  {!!initialArray?.length &&
                    initialArray?.map((row, key) => {
                      const matchclientsData = investedMarginClientsData.find(
                        (item) => item.client_code === row.value
                      );
                      const brokerName = handlenetBrokerName(row.value);
                      return (
                        <tr key={row.id} className="hover:bg-stone-50 transition-colors">
                          <td className="px-4 py-2">{key + 1}</td>
                          <td className="px-4 py-2">
                            {brokerName ? (
                              <img
                                src={`images/brokers/${brokerName.toLowerCase()}.png`}
                                alt={row.value}
                                className="w-[20px] object-contain"
                              />
                            ) : (
                              "-"
                            )}
                          </td>
                          <td className="px-4 py-2">{row.value}</td>
                          <td className="px-4 py-2">{row.clientName}</td>
                          <td className="px-4 py-2">
                            {matchclientsData?.available_balance && matchclientsData?.available_balance !== "NA"
                              ? currencyFormatter(matchclientsData?.available_balance)
                              : "-"}
                          </td>
                          <td className="px-4 py-2">
                            {matchclientsData?.invested_price_sum && matchclientsData?.invested_price_sum !== "NA"
                              ? currencyFormatter(matchclientsData?.invested_price_sum)
                              : "-"}
                          </td>
                          <td className="px-4 py-2">
                            <input
                              type="number"
                              className="w-[80px] rounded border border-stone-300 px-2 py-1 text-sm outline-none focus:border-emerald-500"
                              value={InputWebhook[key] || ""}
                              onChange={(e) => {
                                const updatedInput = [...InputWebhook];
                                updatedInput[key] = e.target.value;
                                setInputWebhook(updatedInput);
                              }}
                            />
                          </td>
                          <td className="px-4 py-2">
                            {handlenetMarginAvailable(row.value) || "-"}
                          </td>
                          <td className="px-4 py-2">
                            <div className="flex justify-center">
                              <button
                                type="button"
                                onClick={() => handlerDelete(row?.value, key)}
                                className="p-1.5 text-stone-400 hover:text-rose-600 hover:bg-rose-50 rounded transition-colors"
                              >
                                <IconTrash size={18} strokeWidth={2} />
                              </button>
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  {(!initialArray || initialArray.length === 0) && (
                    <tr>
                      <td colSpan="9" className="px-4 py-8 text-center text-stone-500">
                        No clients added yet. Use the dropdown above to add clients.
                      </td>
                    </tr>
                  )}
                </>
              ) : (
                <>
                  {!!groupClientsData?.length &&
                    groupClientsData?.map((row, key) => {
                      const matchclientsData = investedMarginClientsData.find(
                        (item) => item.client_code === row.value
                      );
                      const brokerName = handlenetBrokerName(row.value);
                      return (
                        <tr key={row.id} className="hover:bg-stone-50 transition-colors">
                          <td className="px-4 py-2">{key + 1}</td>
                          <td className="px-4 py-2">
                            {brokerName ? (
                              <img
                                src={`images/brokers/${brokerName.toLowerCase()}.png`}
                                alt={row.value}
                                className="w-[20px] object-contain"
                              />
                            ) : (
                              "-"
                            )}
                          </td>
                          <td className="px-4 py-2">{row.value}</td>
                          <td className="px-4 py-2">{row.clientName}</td>
                          <td className="px-4 py-2">
                            {matchclientsData?.available_balance && matchclientsData?.available_balance !== "NA"
                              ? currencyFormatter(matchclientsData?.available_balance)
                              : "-"}
                          </td>
                          <td className="px-4 py-2">
                            {matchclientsData?.invested_price_sum && matchclientsData?.invested_price_sum !== "NA"
                              ? currencyFormatter(matchclientsData?.invested_price_sum)
                              : "-"}
                          </td>
                          <td className="px-4 py-2">
                            <input
                              type="number"
                              className="w-[80px] rounded border border-stone-300 px-2 py-1 text-sm outline-none focus:border-emerald-500"
                              value={groupInputWebhook[key] || ""}
                              onChange={(e) => {
                                const updatedInput = [...groupInputWebhook];
                                updatedInput[key] = e.target.value;
                                setGroupInputWebhook(updatedInput);
                              }}
                            />
                          </td>
                          <td className="px-4 py-2">
                            {handlenetMarginAvailable(row.value) || "-"}
                          </td>
                        </tr>
                      );
                    })}
                  {(!groupClientsData || groupClientsData.length === 0) && (
                    <tr>
                      <td colSpan="8" className="px-4 py-8 text-center text-stone-500">
                        No groups selected yet. Use the dropdown above to add groups.
                      </td>
                    </tr>
                  )}
                </>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default WebhookClient;
