import React, { useState, useEffect, useMemo, useRef } from "react";
import crypto from "crypto";
import Select from "react-select";
import {
  updateBasketDataHandler,
  MarginDetail,
  DeleteWebHookClientsDetail,
} from "@services/transactions/transactions.service";
import { useGlobalContext } from "../context/GlobalContext";
import { toast } from "react-toastify";

import { forOwn } from "lodash";
import Multiselect from "multiselect-react-dropdown";
import { currencyFormatter } from "../helpers";
import { environment } from "@environments/environment";
import { formatNumber } from "../component/dashboard/dashboardTables/helpers";
import { Copy, RefreshCw, CheckCheck, Trash2 } from "lucide-react";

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

const initialDisableState = {
  webhookTitle: true,
  orderSide: true,
  // orderType: true,
  productType: true,
  // price: true,
  webHookUrl: true,
  clientDetails: true,
};

const EditWebHook = ({
  openModel,
  setOpenModel,
  handleWebhookData,
  webhookId,
  dataId,
}) => {
  const {
    getClientsIds,
    clients,
    group_Clients,
    selectedGroup,
    setSelectedGroup,
    addClients,
    groupInputList,
    InputWebhook,
    setInputWebhook,
    groupInputWebhook,
    setGroupInputWebhook,
    groupClientsData,
    setGroupClientsData,
    clientsData,
    addWebHooksGroupsClients,
    setWebhookGroupDefaultQuantity,
    webhookGroupDefaultQuantity,
    getClientsInvestedMargin,
  } = useGlobalContext();
  const [inputTextData, setinputTextData] = useState(
    `${environment.webhookBaseUrl}/websocket/tradeView-data`
  );
  const [copyMessage, setCopyMessage] = useState("");
  const [isJsonCopied, setIsJsonCopied] = useState(false);
  const [reGenerateMessage, setReGenerateMessage] = useState("");

  const [numberToEncrypt, setNumberToEncrypt] = useState("");
  const [secretKey, setSecretKey] = useState("");
  const [selectTab, setSelectTab] = useState(
    Boolean(webhookId?.group_name) ? true : false
  );
  const [clientidData, setClientIdData] = useState([]);
  const [marginData, setMarginData] = useState([]);
  const [formData, setFormData] = useState({
    webhook_title: webhookId?.webhook_title && webhookId?.webhook_title,
    order_side: webhookId?.order_side && webhookId?.order_side,
    order_type: webhookId?.order_type && webhookId?.order_type,
    product_type: webhookId?.product_type && webhookId?.product_type,
    // limit_price:
    //   webhookId?.product_type && webhookId?.product_type === "LIMIT"
    //     ? webhookId?.product_type && webhookId?.product_type
    //     : 0,
    webhook_unique_code:
      webhookId?.webhook_unique_code && webhookId?.webhook_unique_code,
    order_validity: webhookId?.order_validity,
    clients: webhookId?.group_name ? [] : webhookId?.client_details || [],
    group_name: webhookId?.group_name || "",
    is_active: webhookId?.is_active,
  });
  const [selectedOption, setSelectedOption] = useState(null);
  const [investedMarginClientsData, setInvestedMarginClientsData] = useState(
    []
  );
  const processRef = useRef(false);
  const [isSaveButtonDisabled, setIsSaveButtonDisabled] =
    useState(initialDisableState);

  const [webhookJson, setwebHookJson] = useState({
    // strategy_name: "{{ticker}}",
    exchange: "{{exchange}}",
    symbol: "{{ticker}}",
    order_side: webhookId?.order_side,
    // type:
    //   webhookId?.order_type && webhookId?.order_type === "MARKET"
    //     ? "market"
    //     : "limit",
    product_type:
      webhookId?.product_type && webhookId?.product_type === "NRML"
        ? "delivery"
        : "intraday",
    quantity: 0,
    // validity: "2 Week",
  });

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

  useEffect(() => {
    setIsSaveButtonDisabled({
      webhookTitle: formData.webhook_title?.trim() ? false : true,
      orderSide: formData.order_side ? false : true,
      // orderType: formData.order_type ? false : true,
      productType: formData.product_type ? false : true,
      // price:
      //   formData.order_type === "MARKET"
      //     ? false
      //     : formData.order_type === "LIMIT" &&
      //       +formData.limit_price &&
      //       formData.limit_price >= 0
      //     ? false
      //     : true,
      webHookUrl: formData.webhook_unique_code?.trim() ? false : true,
      clientDetails: (selectTab === false ? formData.clients : groupClientsData)
        .length
        ? false
        : true,
    });
  }, [formData, selectTab, groupClientsData]);

  const isDisabled =
    isSaveButtonDisabled.orderSide ||
    // isSaveButtonDisabled.orderType ||
    // isSaveButtonDisabled.price ||
    isSaveButtonDisabled.productType ||
    isSaveButtonDisabled.webHookUrl ||
    isSaveButtonDisabled.webhookTitle ||
    isSaveButtonDisabled.clientDetails;

  const updateWebhookJson = () => {
    setwebHookJson((prevJson) => ({
      ...prevJson,
      order_side: webhookId?.order_side,
      // type:
      //   webhookId?.order_type && webhookId?.order_type === "MARKET"
      //     ? "market"
      //     : "limit",
      product_type:
        webhookId?.product_type && webhookId?.product_type === "NRML"
          ? "delivery"
          : "intraday",
    }));
  };

  const updateEditWebhookJson = () => {
    setwebHookJson((prevJson) => ({
      ...prevJson,
      order_side: formData.order_side,
      // type: formData.order_type === "MARKET" ? "market" : "limit",
      product_type: formData.product_type === "NRML" ? "delivery" : "intraday",
    }));
  };

  useEffect(() => {
    updateEditWebhookJson();
  }, [formData.order_side, formData.product_type]);

  const clientsOptions = useMemo(() => {
    const selectedClientsWithIds = formData.clients.map(
      (item) => item.client_id
    );
    return (
      formData.clients.length
        ? clientsData.filter(
            (item) => !selectedClientsWithIds.includes(item.clientId)
          )
        : clientsData
    ).map((client) => ({
      value: client.clientId,
      label: `${
        client.clientName
          ? `${client.clientId} (${client.clientName})`
          : `${client.clientId}`
      }`,
      client_id: client.clientId,
      status: "initiated",
    }));
  }, [clientsData, formData.clients]);

  const closeHandler = () => {
    setOpenModel(false);
    setSelectedOption(null);
    setInputWebhook([]);
    setGroupInputWebhook([]);
    setWebhookGroupDefaultQuantity(1);
    setSelectedGroup([]);
    setSelectTab(false);
    setGroupClientsData([]);
  };

  const handleInputChange = (e) => {
    setinputTextData(e.target.value);
  };
  const handleCopyURL = () => {
    const inputField = document.getElementById("inputTextData");
    inputField.select();
    document.execCommand("copy");
    setCopyMessage("Copied!");
    setTimeout(() => setCopyMessage(""), 2000);
  };

  useEffect(() => {
    const currentDate = new Date();
    const timestamp = currentDate.getTime();
    const userId = localStorage.getItem("user_id");
    let concatenatedString = timestamp + userId;
    setNumberToEncrypt(concatenatedString);
    setSecretKey(userId);
  }, []);

  function hashData(data) {
    return crypto
      .createHash("sha256")
      .update(JSON.stringify(data))
      .digest("hex");
  }

  const EncrpytHandler = () => {
    const userId = localStorage.getItem("user_id");
    const dataToHash = {
      id: userId,
      date: new Date().toISOString(),
    };
    const hashedValue = hashData(dataToHash);
    setNumberToEncrypt(hashedValue.slice(0, 12));
    setReGenerateMessage("Regenerated!");
    setTimeout(() => setReGenerateMessage(""), 2000);
  };

  useEffect(() => {
    EncrpytHandler();
  }, []);

  useEffect(() => {
    setFormData(() => ({
      webhook_title: webhookId?.webhook_title && webhookId?.webhook_title,
      order_side: webhookId?.order_side && webhookId?.order_side,
      order_type: webhookId?.order_type && webhookId?.order_type,
      product_type: webhookId?.product_type && webhookId?.product_type,
      // limit_price:
      //   webhookId?.order_type === "LIMIT" ? webhookId.limit_price : 0,
      webhook_unique_code:
        webhookId?.webhook_unique_code && webhookId?.webhook_unique_code,
      order_validity: webhookId?.order_validity,
      clients: webhookId?.group_name ? [] : webhookId?.client_details || [],
      group_name: webhookId?.group_name || "",
      is_active: webhookId?.is_active,
    }));
    updateWebhookJson();

    if (Boolean(webhookId?.group_name)) {
      setSelectedGroup([webhookId.group_name]);
      setSelectTab(Boolean(webhookId?.group_name));
      setGroupInputWebhook(
        webhookId.client_details?.map((item) => +item.quantity) || []
      );
      const updatedGroupClientsData = webhookId?.client_details.map(
        (clData) => {
          const matchedObj = clientsData.find(
            (item) => item.clientId === clData.client_id
          );

          return {
            value: clData?.client_id,
            clientName: matchedObj ? matchedObj?.clientName : "-",
            label: `${
              matchedObj && matchedObj?.clientName
                ? `${clData?.client_id} (${matchedObj?.clientName})`
                : `${clData?.client_id}`
            }`,
            client_id: clData?.client_id,
            status: "initiated",
          };
        }
      );
      setGroupClientsData(updatedGroupClientsData);
    } else {
      setInputWebhook(
        webhookId.client_details?.map((item) => +item.quantity) || []
      );
    }
  }, [webhookId]);

  const newArrayWithoutLabel =
    (selectTab === false ? formData?.clients : groupClientsData)?.map(
      (obj, index) => {
        const { label, value, quantity, status, ...rest } = obj;
        return {
          ...rest,
          quantity: Number(
            selectTab === false ? InputWebhook[index] : groupInputWebhook[index]
          ),
        };
      }
    ) || [];

  const updateWebhookDetailHandler = async () => {
    if (processRef.current) return;
    processRef.current = true;
    const payload = {
      ...formData,
      clients: newArrayWithoutLabel,
      group_name: selectTab === false ? "" : selectedGroup[0] || "",
    };
    try {
      const res = await updateBasketDataHandler(dataId, payload);
      processRef.current = false;
      toast.success(res?.message);
      setOpenModel(false);
      setSelectedOption(null);
      setWebhookGroupDefaultQuantity(1);
      setInputWebhook([]);
      setSelectedGroup([]);
      setGroupClientsData([]);
      setSelectTab(false);
      handleWebhookData();
    } catch (error) {
      console.log("error update webhook", error);
    } finally {
      processRef.current = false;
    }
  };

  useEffect(() => {
    getClientsIds();
  }, []);

  const handleSelectChange = (selected) => {
    setSelectedOption(selected);
  };

  useEffect(() => {
    if (selectedOption) {
      setFormData((prevFormData) => {
        const updatedFormData = {
          ...prevFormData,
          clients: [...prevFormData.clients, selectedOption],
        };
        setInputWebhook((prev) =>
          updatedFormData?.clients.length > prev.length ? [...prev, 1] : prev
        );
        return updatedFormData;
      });
    }
  }, [selectedOption]);

  const handlerDelete = async (id, index) => {
    try {
      setFormData((prevFormData) => {
        if (prevFormData.clients.length === 1) {
          setSelectedOption(null);
          return { ...prevFormData, clients: [] };
        }
        return {
          ...prevFormData,
          clients: prevFormData.clients.filter((row, ind) => ind !== index),
        };
      });
      if (id) {
        const res = await DeleteWebHookClientsDetail(id);
        toast.success(res.message);
      }
      setInputWebhook((prev) => prev.filter((_, ind) => ind !== index));
    } catch (error) {
      console.log("error", error);
    }
  };

  const fetchData = async () => {
    const newClientId = (
      selectTab === false ? formData?.clients : groupClientsData
    )?.map((item) => item?.client_id);
    setClientIdData(newClientId);
    let basketPayload = {
      client_ids: newClientId,
    };
    try {
      const res = await MarginDetail(basketPayload);
      setMarginData(res?.data);
    } catch (error) {
      console.error(error);
    }
  };

  useEffect(() => {
    if (formData?.clients.length || groupClientsData.length) {
      fetchData();
    }
  }, [formData?.clients, groupClientsData]);

  const handlenetMarginAvailable = (label) => {
    let netMarginAvailable;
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

  //   const handlenetBrokerName = (label, marginData) => {
  //     let netMarginAvailable = null; // Initialize netMarginAvailable

  //     if (marginData && marginData.length > 0) {
  //       marginData.forEach((element) => {
  //         for (const key in element) {
  //           if (key === label) {
  //             netMarginAvailable = element[key].Broker;
  //             break; // Exit loop once found
  //           }
  //         }
  //       });
  //     }

  //     return netMarginAvailable;
  //   };

  const handlenetBrokerName = (label) => {
    let netMarginAvailable = null; // Initialize netMarginAvailable
    marginData &&
      marginData.forEach((element) => {
        for (const key in element) {
          if (key === label) {
            netMarginAvailable = element[key].Broker;
            break; // Exit loop once found
          }
        }
      });

    return netMarginAvailable;
  };

  const handleCopy = () => {
    const formattedJson = formatJson(webhookJson);
    navigator.clipboard
      .writeText(formattedJson)
      .then(() => {
        setIsJsonCopied(true);
        // alert("JSON copied to clipboard!");
      })
      .catch((err) => {
        console.error("Could not copy text: ", err);
      });
  };

  const handlerStatus = (e) => {
    setFormData((prev) => ({ ...prev, is_active: e.target.checked }));
  };

  useEffect(() => {
    let timeout;
    if (isJsonCopied) {
      timeout = setTimeout(() => setIsJsonCopied(false), 2000);
    }
    return () => clearTimeout(timeout); // Cleanup timeout
  }, [isJsonCopied]);

  const formatJson = (json) => {
    return JSON.stringify(json, null, 2);
  };

  if (!openModel) return null;

  return (
    <div className="fixed inset-0 z-[999] flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div className="bg-white rounded-xl shadow-[0_4px_20px_rgba(0,0,0,0.1)] w-full max-w-[1000px] flex flex-col max-h-[90vh] overflow-hidden border border-stone-200">

        <div className="px-6 py-4 border-b border-stone-200 bg-stone-50 flex justify-between items-center">
          <h2 className="text-xl font-bold text-emerald-800">Edit WebHook</h2>
        </div>

        <div className="p-6 overflow-y-auto bg-white flex-1">
          <div className="flex md:flex-row gap-6 mb-6">

            <div className="flex-1 flex flex-col gap-5">
              <div className="flex flex-col gap-1">
                <label className="text-sm font-semibold text-stone-700">WebHook Name</label>
                <input
                  type="text"
                  className="rounded-md border border-stone-300 px-3 py-2 text-sm outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 transition-all w-full"
                  placeholder="Enter name"
                  value={formData?.webhook_title || ""}
                  onChange={(e) => setFormData({ ...formData, webhook_title: e.target.value })}
                />
              </div>

              <div className="flex items-center gap-6">
                <label className="text-sm font-semibold text-stone-700 w-24">Order Side</label>
                <div className="flex gap-4">
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-stone-600">
                    <input type="radio" name="editOrderSide" value="BUY" checked={formData?.order_side === "BUY"} onChange={(e) => setFormData({ ...formData, order_side: e.target.value })} className="text-emerald-600 focus:ring-emerald-500 w-4 h-4" />
                    Buy
                  </label>
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-stone-600">
                    <input type="radio" name="editOrderSide" value="SELL" checked={formData?.order_side === "SELL"} onChange={(e) => setFormData({ ...formData, order_side: e.target.value })} className="text-emerald-600 focus:ring-emerald-500 w-4 h-4" />
                    Sell
                  </label>
                </div>
              </div>

              <div className="flex items-center gap-6">
                <label className="text-sm font-semibold text-stone-700 w-24">Product Type</label>
                <div className="flex gap-4">
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-stone-600">
                    <input type="radio" name="editProductType" value="NRML" checked={formData?.product_type === "NRML"} onChange={(e) => setFormData({ ...formData, product_type: e.target.value })} className="text-emerald-600 focus:ring-emerald-500 w-4 h-4" />
                    Delivery
                  </label>
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-stone-600">
                    <input type="radio" name="editProductType" value="MIS" checked={formData?.product_type === "MIS"} onChange={(e) => setFormData({ ...formData, product_type: e.target.value })} className="text-emerald-600 focus:ring-emerald-500 w-4 h-4" />
                    Intraday
                  </label>
                </div>
              </div>

              <div className="flex items-center gap-4">
                <label className="text-sm font-semibold text-stone-700 w-24">WebHook URL</label>
                <div className="flex-1 flex items-center gap-2 relative">
                  <input
                    type="text"
                    className="flex-1 rounded-md border border-stone-300 px-3 py-2 text-sm outline-none bg-stone-50 text-stone-600"
                    value={`${inputTextData}/${formData?.webhook_unique_code}/`}
                    onChange={handleInputChange}
                    id="inputTextData"
                    readOnly
                  />
                  <div className="relative flex gap-1 items-center">
                    {copyMessage && (
                      <span className="absolute -top-6 text-[10px] bg-stone-800 text-white px-2 py-0.5 rounded shadow left-1/2 -translate-x-1/2 whitespace-nowrap">{copyMessage}</span>
                    )}
                    <button onClick={handleCopyURL} className="p-1.5 border border-gray-400 h-[36px] w-[36px] flex items-center justify-center hover:bg-stone-100 rounded transition-colors text-stone-500 hover:text-stone-700" title="Copy URL">
                      <Copy size={16} strokeWidth={2} />
                    </button>
                    {reGenerateMessage && (
                      <span className="absolute -top-6 text-[10px] bg-stone-800 text-white px-2 py-0.5 rounded shadow left-1/2 -translate-x-1/2 whitespace-nowrap">{reGenerateMessage}</span>
                    )}
                    <button onClick={EncrpytHandler} className="p-1.5 border border-gray-400 h-[36px] w-[36px] flex justify-center items-center hover:bg-stone-100 rounded transition-colors text-stone-500 hover:text-stone-700" title="Generate New">
                      <RefreshCw size={16} strokeWidth={2} />
                    </button>
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-6">
                <label className="text-sm font-semibold text-stone-700 w-24">Status</label>
                <label className="relative inline-flex items-center cursor-pointer">
                  <input type="checkbox" className="sr-only peer" checked={formData.is_active} onChange={handlerStatus} />
                  <div className="w-9 h-5 bg-stone-200 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-emerald-500"></div>
                </label>
              </div>
            </div>

            <div className="w-[280px] relative">
              <div className="bg-stone-50 border border-stone-200 rounded-lg p-4 h-full relative">
                <pre className="text-[15px] text-stone-700 whitespace-pre-wrap break-all font-mono">{formatJson(webhookJson)}</pre>
                <button onClick={handleCopy} className="absolute bottom-3 right-3 p-1.5 hover:bg-stone-200 rounded transition-colors bg-white border border-stone-200 shadow-sm flex items-center gap-1.5 text-[10px] font-semibold text-stone-600">
                  {isJsonCopied ? <CheckCheck size={12} strokeWidth={2.5} className="text-emerald-600" /> : <Copy size={12} strokeWidth={2} className="text-stone-500" />}
                  {isJsonCopied ? "Copied" : "Copy"}
                </button>
              </div>
            </div>

          </div>

          {/* Client / Group Tabs & Select */}
          <div className="flex items-center justify-between gap-4 w-full mb-2">
            <div className="flex-1 min-w-0">
              {selectTab === false ? (
                <div className="w-full">
                  <Select
                    value={selectedOption}
                    onChange={handleSelectChange}
                    options={clientsOptions}
                    menuPortalTarget={isClient ? document.body : null}
                    isSearchable={true}
                    placeholder="Select Client"
                    styles={customStyles}
                    displayValue="label"
                    selectedValueDecorator={(selected, _options) => _options?.value}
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
                      onSelect={(item) => setSelectedGroup(item)}
                      options={Object?.keys(group_Clients)}
                      placeholder="Select Group"
                      styles={customStyles}
                    />
                  </div>
                  <div className="w-[100px]">
                    <input className="w-full rounded-md border border-stone-300 px-3 py-1.5 text-sm outline-none focus:border-emerald-500" type="number" placeholder="Quantity" value={webhookGroupDefaultQuantity} onChange={(e) => setWebhookGroupDefaultQuantity(e.target.value)} />
                  </div>
                  <button type="button" className="rounded-md bg-emerald-600 px-5 py-1.5 text-sm font-semibold text-white shadow-sm transition-all hover:bg-emerald-700 disabled:opacity-50 disabled:cursor-not-allowed" disabled={!selectedGroup.length || webhookGroupDefaultQuantity <= 0} onClick={addWebHooksGroupsClients}>Add</button>
                </div>
              )}
            </div>
            <div className="flex border border-stone-200 rounded-lg overflow-hidden bg-stone-50 shadow-sm w-fit shrink-0">
              <button type="button" className={`px-5 py-1.5 text-sm font-semibold transition-colors ${selectTab === false ? "bg-emerald-600 text-white" : "text-stone-600 hover:bg-stone-100"}`} onClick={() => setSelectTab(false)}>Client</button>
              <button type="button" className={`px-5 py-1.5 text-sm font-semibold transition-colors ${selectTab === true ? "bg-emerald-600 text-white" : "text-stone-600 hover:bg-stone-100"}`} onClick={() => setSelectTab(true)}>Group</button>
            </div>
          </div>

          {/* Table */}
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
                      {!!formData.clients.length && formData.clients.map((row, key) => {
                        const matchedObj = clientsData.find((item) => item.clientId === row.client_id) || { clientName: "-" };
                        const matchclientsData = investedMarginClientsData.find((item) => item.client_code === row.client_id);
                        const brokerName = handlenetBrokerName(row.client_id);
                        return (
                          <tr key={row.id || key} className="hover:bg-stone-50 transition-colors">
                            <td className="px-4 py-2">{key + 1}</td>
                            <td className="px-4 py-2">
                              {brokerName ? <img src={`images/brokers/${brokerName.toLowerCase()}.png`} alt={row.client_id} className="w-[20px] object-contain" /> : "-"}
                            </td>
                            <td className="px-4 py-2">{row.client_id}</td>
                            <td className="px-4 py-2">{matchedObj.clientName}</td>
                            <td className="px-4 py-2">{matchclientsData?.available_balance && matchclientsData?.available_balance !== "NA" ? currencyFormatter(matchclientsData?.available_balance) : "-"}</td>
                            <td className="px-4 py-2">{matchclientsData?.invested_price_sum && matchclientsData?.invested_price_sum !== "NA" ? currencyFormatter(matchclientsData?.invested_price_sum) : "-"}</td>
                            <td className="px-4 py-2">
                              <input type="text" className="w-16 rounded-md border border-stone-300 px-2 py-1 text-sm outline-none focus:border-emerald-500" value={InputWebhook[key]} onChange={(e) => { const updatedInput = [...InputWebhook]; updatedInput[key] = e.target.value; setInputWebhook(updatedInput); }} />
                            </td>
                            <td className="px-4 py-2">{handlenetMarginAvailable(row.client_id) || "-"}</td>
                            <td className="px-4 py-2 text-center">
                              <button onClick={() => handlerDelete(row?.id, key)} className="text-red-500 hover:text-red-700 transition-colors p-1">
                                <Trash2 size={16} strokeWidth={2} />
                              </button>
                            </td>
                          </tr>
                        );
                      })}
                      {!formData.clients.length && (
                        <tr><td colSpan="9" className="px-4 py-8 text-center text-stone-400 text-sm">No clients added yet. Use the dropdown above to add clients.</td></tr>
                      )}
                    </>
                  ) : (
                    <>
                      {!!groupClientsData?.length && groupClientsData.map((row, key) => {
                        const matchclientsData = investedMarginClientsData.find((item) => item.client_code === row.value);
                        const brokerName = handlenetBrokerName(row.value);
                        return (
                          <tr key={row.id || key} className="hover:bg-stone-50 transition-colors">
                            <td className="px-4 py-2">{key + 1}</td>
                            <td className="px-4 py-2">
                              {brokerName ? <img src={`images/brokers/${brokerName.toLowerCase()}.png`} alt={row.value} className="w-[20px] object-contain" /> : "-"}
                            </td>
                            <td className="px-4 py-2">{row.value}</td>
                            <td className="px-4 py-2">{row.clientName || "-"}</td>
                            <td className="px-4 py-2">{matchclientsData?.available_balance && matchclientsData?.available_balance !== "NA" ? currencyFormatter(matchclientsData?.available_balance) : "-"}</td>
                            <td className="px-4 py-2">{matchclientsData?.invested_price_sum && matchclientsData?.invested_price_sum !== "NA" ? currencyFormatter(matchclientsData?.invested_price_sum) : "-"}</td>
                            <td className="px-4 py-2">
                              <input type="text" className="w-16 rounded-md border border-stone-300 px-2 py-1 text-sm outline-none focus:border-emerald-500" value={groupInputWebhook[key]} onChange={(e) => { const updatedInput = [...groupInputWebhook]; updatedInput[key] = e.target.value; setGroupInputWebhook(updatedInput); }} />
                            </td>
                            <td className="px-4 py-2">{handlenetMarginAvailable(row.value) || "-"}</td>
                          </tr>
                        );
                      })}
                      {!groupClientsData?.length && (
                        <tr><td colSpan="8" className="px-4 py-8 text-center text-stone-400 text-sm">No group clients added yet. Select a group above.</td></tr>
                      )}
                    </>
                  )}
                </tbody>
              </table>
            </div>
          </div>

        </div>

        <div className="px-6 py-4 border-t border-stone-200 bg-stone-50 flex justify-end gap-3">
          <button type="button" className="px-5 py-2 text-sm font-semibold text-stone-700 bg-white border border-stone-300 rounded-md shadow-sm hover:bg-stone-50 transition-colors" onClick={closeHandler}>Cancel</button>
          <button type="button" className="px-5 py-2 text-sm font-semibold text-white bg-emerald-600 rounded-md shadow-sm hover:bg-emerald-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed" disabled={isDisabled} onClick={updateWebhookDetailHandler}>Update</button>
        </div>

      </div>
    </div>
  );
};
export default EditWebHook;

