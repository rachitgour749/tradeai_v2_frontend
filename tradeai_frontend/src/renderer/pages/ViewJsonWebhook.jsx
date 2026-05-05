import React, { useState, useEffect } from "react";
import crypto from "crypto";
import { CreateWebHookDetail } from "@services/transactions/transactions.service";
import { useGlobalContext } from "../context/GlobalContext";
import { toast } from "react-toastify";

import axios from "axios";
import { IoClose } from "react-icons/io5";
import { environment } from "@environments/environment";

const ViewJsonWebhook = ({ openModel, setOpenModel, handleWebhookData, webhookId }) => {
  const { initialArray, InputWebhook } = useGlobalContext();
  const [isChecked, setChecked] = useState(false);
  const [tabBasket, setTabBasket] = useState(false);
  const [selectTab, setselectTabs] = useState(false);
  const [inputTextData, setinputTextData] = useState("35.154.137.97:8000");
  const [copyMessage, setCopyMessage] = useState("");

  const [numberToEncrypt, setNumberToEncrypt] = useState("");
  const [secretKey, setSecretKey] = useState("");
  const [WebHookName, setWebHookName] = useState("");
  const [orderside, setOrderside] = useState("");
  const [ordertype, setOrderType] = useState("");
  const [ProductType, setProductType] = useState("");
  const [Price, setPrice] = useState("");

  const closeHandler = () => {
    setOpenModel(false);
  };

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
  };

  useEffect(() => {
    EncrpytHandler();
  }, []);

  const createWebhookHandler = async () => {
    const newArrayWithoutLabel = initialArray?.length > 0
      ? initialArray?.map((obj, index) => {
          const { label, value, status, ...rest } = obj;
          return {
            quantity: Number(InputWebhook[index]),
            ...rest,
          };
        })
      : "";
    const payload = {
      webhook_title: WebHookName,
      order_side: orderside,
      order_type: ordertype,
      product_type: ProductType,
      limit_price: ordertype === "LIMIT" ? Price : 0,
      order_validity: 7,
      webhook_unique_code: numberToEncrypt,
      clients: newArrayWithoutLabel,
    };

    try {
      const res = await CreateWebHookDetail(payload);
      toast.success(res?.message);
      setOpenModel(false);
      handleWebhookData();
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
    } catch (error) {}
  };

  const beautifyJson = (jsonString) => {
    try {
      const jsonObject = JSON.parse(jsonString);
      return JSON.stringify(jsonObject, null, 2);
    } catch (error) {
      return "Invalid JSON";
    }
  };

  if (!openModel) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4 border border-red-700">
      <div className="bg-white rounded-xl shadow-[0_4px_20px_rgba(0,0,0,0.1)] w-full max-w-3xl flex flex-col max-h-[90vh] overflow-hidden border border-stone-200">
        <div className="flex justify-between items-center px-6 py-4 border-b border-stone-200 bg-stone-50">
          <h5 className="font-bold text-lg text-stone-800">WebHook View Json</h5>
          <button
            onClick={closeHandler}
            className="text-stone-500 hover:bg-stone-200 p-1.5 rounded-full transition-colors"
          >
            <IoClose size={20} />
          </button>
        </div>
        
        <div className="p-6 overflow-auto bg-stone-50 flex-1">
          {webhookId?.history?.length > 0 ? (
            <div className="bg-stone-900 rounded-lg p-4 overflow-x-auto shadow-inner">
              <pre className="text-sm text-emerald-400 font-mono whitespace-pre-wrap break-all">
                {beautifyJson(JSON.stringify(webhookId?.history))}
              </pre>
            </div>
          ) : (
            <div className="flex items-center justify-center py-12">
              <p className="text-stone-500 font-medium">Record Not Found</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
export default ViewJsonWebhook;
