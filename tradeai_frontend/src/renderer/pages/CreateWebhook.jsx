import React, { useState, useEffect, useRef } from "react";
import crypto from "crypto";
import WebhookClient from "./WebhookClient";
import { CreateWebHookDetail } from "@services/transactions/transactions.service";
import { useGlobalContext } from "../context/GlobalContext";
import { toast } from "react-toastify";

import axios from "axios";
import { environment } from "@environments/environment";
import { Copy, RefreshCw, CheckCheck } from "lucide-react";

const initialDisableState = {
  webhookTitle: true,
  orderSide: true,
  productType: true,
  webHookUrl: true,
  clientDetails: true,
};

const CreateWebhook = ({ openModel, setOpenModel, handleWebhookData }) => {
  const {
    initialArray,
    InputWebhook,
    setInputWebhook,
    setInitialArray,
    setGroupClientsData,
    groupInputWebhook,
    setGroupInputWebhook,
    selectedGroup,
    setSelectedGroup,
    groupClientsData,
    webhookGroupDefaultQuantity,
    setWebhookGroupDefaultQuantity,
  } = useGlobalContext();

  const [isChecked, setChecked] = useState(false);
  const [tabBasket, setTabBasket] = useState(false);
  const [selectTab, setSelectTab] = useState(false);
  const [inputTextData, setinputTextData] = useState(
    `${environment.webhookBaseUrl}/websocket/tradeView-data`
  );

  const [copyMessage, setCopyMessage] = useState("");
  const [isJsonCopied, setIsJsonCopied] = useState(false);
  const [reGenerateMessage, setReGenerateMessage] = useState("");
  const inputRef = useRef(null);
  const processRef = useRef(false);

  const [numberToEncrypt, setNumberToEncrypt] = useState("");
  const [secretKey, setSecretKey] = useState("");
  const [WebHookName, setWebHookName] = useState("");
  const [orderside, setOrderside] = useState("");
  const [ordertype, setOrderType] = useState("");
  const [ProductType, setProductType] = useState("");
  const [isActive, setIsActive] = useState(true);
  const [Price, setPrice] = useState("");
  const [isSaveButtonDisabled, setIsSaveButtonDisabled] = useState(initialDisableState);

  useEffect(() => {
    setIsSaveButtonDisabled({
      webhookTitle: WebHookName?.trim() ? false : true,
      orderSide: orderside ? false : true,
      productType: ProductType ? false : true,
      webHookUrl: inputTextData?.trim() ? false : true,
      clientDetails: (selectTab === false ? initialArray : groupClientsData).length ? false : true,
    });
  }, [
    WebHookName,
    orderside,
    ProductType,
    initialArray,
    inputTextData,
    groupClientsData,
    selectTab,
  ]);

  const isDisabled =
    isSaveButtonDisabled.orderSide ||
    isSaveButtonDisabled.productType ||
    isSaveButtonDisabled.webHookUrl ||
    isSaveButtonDisabled.webhookTitle ||
    isSaveButtonDisabled.clientDetails;

  const [webhookJson, setwebHookJson] = useState({
    exchange: "{{exchange}}",
    symbol: "{{ticker}}",
    order_side: orderside || "BUY",
    product_type: ProductType === "MIS" ? "intraday" : "delivery",
    quantity: 0,
  });

  const closeHandler = () => {
    setOpenModel(false);
    setProductType("");
    setOrderType("");
    setOrderside("");
    setPrice("");
    setWebHookName("");
    setInputWebhook([]);
    setWebhookGroupDefaultQuantity(1);
    setIsSaveButtonDisabled(initialDisableState);
    setSelectedGroup([]);
    setInitialArray([]);
    setSelectTab(false);
    setGroupClientsData([]);
    setGroupInputWebhook([]);
  };

  const updateWebhookJson = () => {
    setwebHookJson((prevJson) => ({
      ...prevJson,
      order_side: orderside || "BUY",
      product_type: ProductType === "MIS" ? "intraday" : "delivery",
    }));
  };

  useEffect(() => {
    updateWebhookJson();
  }, [ordertype, ProductType, orderside]);

  const handleInputChange = (e) => {
    setinputTextData(e.target.value);
  };

  const handleCopyURL = () => {
    const inputField = document.getElementById("inputTextData");
    if(inputField) {
      inputField.select();
      document.execCommand("copy");
      setCopyMessage("Copied!");
      setTimeout(() => setCopyMessage(""), 2000);
    }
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
    return crypto.createHash("sha256").update(JSON.stringify(data)).digest("hex");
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

  const createWebhookHandler = async () => {
    if (processRef.current) return;
    processRef.current = true;
    const newArrayWithoutLabel = (selectTab === false ? initialArray : groupClientsData)?.map((obj, index) => {
      const { label, value, status, ...rest } = obj;
      return {
        ...rest,
        quantity: Number(selectTab === false ? InputWebhook[index] : groupInputWebhook[index]) || 1,
      };
    });
    const payload = {
      webhook_title: WebHookName,
      order_side: orderside,
      order_type: "MARKET",
      product_type: ProductType,
      order_validity: 7,
      webhook_unique_code: numberToEncrypt,
      clients: newArrayWithoutLabel,
      group_name: selectTab === false ? "" : selectedGroup[0] || "",
      is_active: isActive,
    };

    try {
      const res = await CreateWebHookDetail(payload);
      processRef.current = false;
      toast.success(res?.message);
      setOpenModel(false);
      setInputWebhook([]);
      setGroupClientsData([]);
      setGroupInputWebhook([]);
      setWebhookGroupDefaultQuantity(1);
      setSelectedGroup([]);
      setPrice("");
      setWebHookName("");
      setInitialArray([]);
      setProductType("");
      setOrderType("");
      setOrderside("");
      setSelectTab(false);
      setIsSaveButtonDisabled(initialDisableState);
      handleWebhookData();
      EncrpytHandler();

      if (res?.message === "Webhook details and associated clients saved successfully.") {
        const userId = localStorage.getItem("user_id");
        const payloaddata = {
          user_id: userId,
          unique_code: numberToEncrypt,
        };
        const response = await axios.post(
          `${environment.webhookBaseUrl}/websocket/webhookMaster-data/`,
          payloaddata
        );
        return response;
      }
    } catch (error) {
      console.log("webhook saving error", error);
    } finally {
      processRef.current = false;
    }
  };

  const formatJson = (json) => {
    return JSON.stringify(json, null, 2);
  };

  const handleCopy = () => {
    const formattedJson = formatJson(webhookJson);
    navigator.clipboard
      .writeText(formattedJson)
      .then(() => {
        setIsJsonCopied(true);
      })
      .catch((err) => {
        console.error("Could not copy text: ", err);
      });
  };

  const handlerStatus = (e) => {
    setIsActive(e.target.checked);
  };

  useEffect(() => {
    let timeout;
    if (isJsonCopied) {
      timeout = setTimeout(() => setIsJsonCopied(false), 2000);
    }
    return () => clearTimeout(timeout);
  }, [isJsonCopied]);

  if (!openModel) return null;

  return (
    <div className="fixed inset-0 z-[999] flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div className="bg-white rounded-xl shadow-[0_4px_20px_rgba(0,0,0,0.1)] w-full max-w-[1000px] flex flex-col max-h-[90vh] overflow-hidden border border-stone-200">
        
        <div className="px-6 py-4 border-b border-stone-200 bg-stone-50 flex justify-between items-center">
          <h2 className="text-xl font-bold text-emerald-800">Create WebHook</h2>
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
                  value={WebHookName}
                  onChange={(e) => setWebHookName(e.target.value)}
                />
              </div>

              <div className="flex items-center gap-6">
                <label className="text-sm font-semibold text-stone-700 w-24">Order Side</label>
                <div className="flex gap-4">
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-stone-600">
                    <input
                      type="radio"
                      name="orderSide"
                      value="BUY"
                      checked={orderside === "BUY"}
                      onChange={(e) => setOrderside(e.target.value)}
                      className="text-emerald-600 focus:ring-emerald-500 w-4 h-4"
                    />
                    Buy
                  </label>
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-stone-600">
                    <input
                      type="radio"
                      name="orderSide"
                      value="SELL"
                      checked={orderside === "SELL"}
                      onChange={(e) => setOrderside(e.target.value)}
                      className="text-emerald-600 focus:ring-emerald-500 w-4 h-4"
                    />
                    Sell
                  </label>
                </div>
              </div>

              <div className="flex items-center gap-6">
                <label className="text-sm font-semibold text-stone-700 w-24">Product Type</label>
                <div className="flex gap-4">
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-stone-600">
                    <input
                      type="radio"
                      name="productType"
                      value="NRML"
                      checked={ProductType === "NRML"}
                      onChange={(e) => setProductType(e.target.value)}
                      className="text-emerald-600 focus:ring-emerald-500 w-4 h-4"
                    />
                    Delivery
                  </label>
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-stone-600">
                    <input
                      type="radio"
                      name="productType"
                      value="MIS"
                      checked={ProductType === "MIS"}
                      onChange={(e) => setProductType(e.target.value)}
                      className="text-emerald-600 focus:ring-emerald-500 w-4 h-4"
                    />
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
                    value={`${inputTextData}/${numberToEncrypt}/`}
                    onChange={handleInputChange}
                    id="inputTextData"
                    readOnly
                  />
                  <div className="relative flex gap-1 items-center">
                    {copyMessage && (
                      <span className="absolute -top-6 text-[10px] bg-stone-800 text-white px-2 py-0.5 rounded shadow left-1/2 -translate-x-1/2 whitespace-nowrap">
                        {copyMessage}
                      </span>
                    )}
                    <button onClick={handleCopyURL} className="p-1.5 border border-gray-400 h-[36px] w-[36px] flex items-center justify-center hover:bg-stone-100 rounded transition-colors text-stone-500 hover:text-stone-700" title="Copy URL">
                      <Copy size={16} strokeWidth={2} />
                    </button>
                    {reGenerateMessage && (
                      <span className="absolute -top-6 text-[10px]  bg-stone-800 text-white px-2 py-0.5 rounded shadow left-1/2 -translate-x-1/2 whitespace-nowrap">
                        {reGenerateMessage}
                      </span>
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
                  <input type="checkbox" className="sr-only peer" checked={isActive} onChange={handlerStatus} />
                  <div className="w-9 h-5 bg-stone-200 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-emerald-500"></div>
                </label>
              </div>
            </div>

            <div className="w-[280px] relative">
              <div className="bg-stone-50 border border-stone-200 rounded-lg p-4 h-full relative">
                <pre className="text-[15px] text-stone-700 whitespace-pre-wrap break-all font-mono">
                  {formatJson(webhookJson)}
                </pre>
                <button
                  onClick={handleCopy}
                  className="absolute bottom-3 right-3 p-1.5 hover:bg-stone-200 rounded transition-colors bg-white border border-stone-200 shadow-sm flex items-center gap-1.5 text-[10px] font-semibold text-stone-600"
                >
                  {isJsonCopied ? (
                    <CheckCheck size={12} strokeWidth={2.5} className="text-emerald-600" />
                  ) : (
                    <Copy size={12} strokeWidth={2} className="text-stone-500" />
                  )}
                  {isJsonCopied ? "Copied" : "Copy"}
                </button>
              </div>
            </div>
            
          </div>

          <WebhookClient selectTab={selectTab} setSelectTab={setSelectTab} />

        </div>

        <div className="px-6 py-4 border-t border-stone-200 bg-stone-50 flex justify-end gap-3">
          <button
            type="button"
            className="px-5 py-2 text-sm font-semibold text-stone-700 bg-white border border-stone-300 rounded-md shadow-sm hover:bg-stone-50 transition-colors"
            onClick={closeHandler}
          >
            Cancel
          </button>
          <button
            type="button"
            className="px-5 py-2 text-sm font-semibold text-white bg-emerald-600 rounded-md shadow-sm hover:bg-emerald-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={isDisabled}
            onClick={createWebhookHandler}
          >
            Save
          </button>
        </div>

      </div>
    </div>
  );
};
export default CreateWebhook;
