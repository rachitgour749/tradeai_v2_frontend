import React, { useEffect, useState, useRef, useCallback } from "react";
import CreateWebhook from "./CreateWebhook";
import {
  getWebhookData,
  DeleteBasketHandler,
  updateBasketIdHandler,
} from "@services/transactions/transactions.service";
import { toast } from "react-toastify";

import { IconEye, IconPencil, IconTrash } from "@tabler/icons-react";
import EditWebHook from "./EditWebHook";
import ViewJsonWebhook from "./ViewJsonWebhook";
import { environment } from "@environments/environment";
import Image from "next/image";

const Webhook = () => {
  const [openModel, setOpenModel] = useState(false);
  const [EditopenModel, setEditopenModel] = useState(false);
  const [viewJson, setViewJson] = useState(false);
  const [WebhookData, setWebhookData] = useState([]);
  const [webhookId, setWebhookId] = useState("");
  const [dataId, setDataId] = useState("");

  const handleWebhookData = async () => {
    try {
      const res = await getWebhookData();
      if (Array.isArray(res)) {
        const result = res.map((item, index) => ({ ...item, index: index + 1 }));
        setWebhookData(result);
      } else {
        console.warn("Webhook data is not an array:", res);
        setWebhookData([]);
      }
    } catch (error) {
      console.error(error);
    }
  };

  useEffect(() => {
    handleWebhookData();
  }, []);

  const handlerBasketDelete = async (id) => {
    try {
      const res = await DeleteBasketHandler(id);
      toast.success(res?.message);
      setWebhookData((prev) =>
        prev
          .filter((item) => item.id !== id)
          .map((elem, ind) => ({ ...elem, index: ind + 1 }))
      );
    } catch (error) {
      console.error(error);
    }
  };

  const handleWebhookDetail = async (id, data) => {
    setDataId(id);
    try {
      const res = await updateBasketIdHandler(id);
      setWebhookId(res);
    } catch (error) {
      console.error(error);
    }
    if (data === "json") {
      setViewJson(!viewJson);
    } else if (data === "edit") {
      setEditopenModel(true);
    }
  };

  return (
    <div className="w-full h-[calc(100vh-70px)] pb-8 pt-4 px-4">
      <CreateWebhook
        openModel={openModel}
        setOpenModel={setOpenModel}
        handleWebhookData={handleWebhookData}
      />
      <EditWebHook
        openModel={EditopenModel}
        setOpenModel={setEditopenModel}
        webhookId={webhookId}
        handleWebhookData={handleWebhookData}
        dataId={dataId}
      />

      <ViewJsonWebhook
        openModel={viewJson}
        setOpenModel={setViewJson}
        webhookId={webhookId}
        handleWebhookData={handleWebhookData}
        dataId={dataId}
      />

      <div className="mx-auto w-full max-w-7xl rounded-[6px] bg-white shadow-[0_2px_12px_rgba(0,0,0,0.06)] border border-stone-200 overflow-hidden flex flex-col h-[calc(100vh-120px)]">
        <div className="bg-gradient-to-r from-wealth-800 to-wealth-900 px-6 py-2 flex justify-between items-center relative">
          <h2 className="text-[18px] font-bold text-white">WebHook Detail</h2>
          <button
            className="flex items-center gap-2 rounded-[5px] bg-wealth-800/70 border border-wealth-700  px-3 py-1 text-sm font-semibold text-white shadow-md transition-all hover:bg-wealth-900/70 active:scale-95"
            onClick={() => setOpenModel(true)}
          >
            Create Webhook
          </button>
        </div>

        <div className="flex-1 overflow-auto bg-stone-50/30 p-4">
          <div className="rounded-xl border border-stone-200 bg-white shadow-sm overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm whitespace-nowrap">
                <thead className="bg-stone-100/80 text-stone-600 font-semibold uppercase tracking-wider text-[11px] border-b border-stone-200">
                  <tr>
                    <th className="px-6 py-4">S. No.</th>
                    <th className="px-6 py-4">Webhook Name</th>
                    <th className="px-6 py-4">URL</th>
                    <th className="px-6 py-4">Expiry</th>
                    <th className="px-6 py-4">Order Side</th>
                    <th className="px-6 py-4">Product Type</th>
                    <th className="px-6 py-4">Order Type</th>
                    <th className="px-6 py-4 text-center">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-stone-200 text-stone-700 font-medium">
                  {WebhookData?.map((item) => (
                    <tr key={item.id} className="hover:bg-stone-50/80 transition-colors">
                      <td className="px-6 py-3.5">{item.index}</td>
                      <td className="px-6 py-3.5 font-semibold text-stone-800">{item?.webhook_title}</td>
                      <td className="px-6 py-3.5">
                        <UrlWebhook item={item} />
                      </td>
                      <td className="px-6 py-3.5 text-stone-500">{`${item?.order_validity} days`}</td>
                      <td className="px-6 py-3.5">
                        <span className={`px-2.5 py-1 rounded-md text-[11px] font-bold tracking-wide uppercase ${
                          item?.order_side?.toLowerCase() === 'buy' 
                            ? 'bg-emerald-100 text-emerald-700' 
                            : 'bg-rose-100 text-rose-700'
                        }`}>
                          {item?.order_side}
                        </span>
                      </td>
                      <td className="px-6 py-3.5">{item?.product_type}</td>
                      <td className="px-6 py-3.5">{item?.order_type}</td>
                      <td className="px-6 py-3.5">
                        <div className="flex items-center justify-center gap-3">
                          <button
                            onClick={() => handleWebhookDetail(item?.id, "json")}
                            className="p-1.5 text-stone-500 hover:text-wealth-600 hover:bg-wealth-50 rounded-lg transition-colors"
                            title="View JSON"
                          >
                            <IconEye size={18} strokeWidth={2} />
                          </button>
                          <button
                            onClick={() => handleWebhookDetail(item?.id, "edit")}
                            className="p-1.5 text-stone-500 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
                            title="Edit"
                          >
                            <IconPencil size={18} strokeWidth={2} />
                          </button>
                          <button
                            onClick={() => handlerBasketDelete(item?.id)}
                            className="p-1.5 text-stone-500 hover:text-rose-600 hover:bg-rose-50 rounded-lg transition-colors"
                            title="Delete"
                          >
                            <IconTrash size={18} strokeWidth={2} />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                  {(!WebhookData || WebhookData.length === 0) && (
                    <tr>
                      <td colSpan="8" className="px-6 py-8 text-center text-stone-500">
                        No webhooks found. Click "Create Webhook +" to add one.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
export default Webhook;

function UrlWebhook({ item }) {
  const imageRef = useRef(null);

  const copyURL = useCallback(() => {
    const url = `${environment.webhookBaseUrl}/websocket/tradeView-data/${item?.webhook_unique_code}/`
    const tempInput = document.createElement("input");
    tempInput.value = url;
    document.body.appendChild(tempInput);
    tempInput.select();
    document.execCommand("copy");
    document.body.removeChild(tempInput);
    toast.success("URL copied to clipboard!");
  }, [item?.webhook_unique_code]);

  return (
    <div 
      className="flex items-center gap-2 cursor-pointer hover:bg-stone-100 p-1.5 rounded-md transition-colors w-fit border border-transparent hover:border-stone-200"
      onClick={copyURL}
      title="Click to copy webhook URL"
    >
      <Image
        src="./images/urlweb.svg"
        ref={imageRef}
        width={18}
        height={18}
        alt="Copy URL"
      />
      <span className="text-[12px] text-stone-500 font-medium truncate max-w-[150px]">
        .../{item?.webhook_unique_code}/
      </span>
    </div>
  );
}
