import React, { memo, useState } from "react";
import { useGlobalContext } from "../../context/GlobalContext";
import { toast } from "react-toastify";

import { tradeExcelUploadHandler } from "@services/transactions/transactions.service";
import { useRouter } from "next/router";
import { X, FileSpreadsheet, CloudUpload } from "lucide-react";

function UploadExcelSheetModal({ toggle, setToggle }) {
  const [uploadedFileName, setUploadedFileName] = useState("");
  const { tradeExcelFile, setTradeExcelFile, loginData, setExcelOrderItems, setEventId } = useGlobalContext();

  const router = useRouter();

  const handleDrop = (e) => {
    e.preventDefault();
    const droppedFile = e.dataTransfer.files[0];
    if (validateExcel(droppedFile)) {
      setUploadedFileName(droppedFile.name);
      setTradeExcelFile(droppedFile);
    }
  };

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (validateExcel(selectedFile)) {
      setUploadedFileName(selectedFile.name);
      setTradeExcelFile(selectedFile);
    }
  };

  const validateExcel = (tradeExcelFile) => {
    return tradeExcelFile && tradeExcelFile.name.match(/\.(xls|xlsx)$/i);
  };

  const handleDragOver = (e) => e.preventDefault();

  const handleUpload = async () => {
    if (!tradeExcelFile) {
      toast.warn(`Please select an Excel file.`);
      return;
    }
    const formData = new FormData();
    formData.append("file", tradeExcelFile);
    formData.append("dealer_id", loginData.user_id);

    try {
      const res = await tradeExcelUploadHandler(formData);
      toast.success(res.message);
      setExcelOrderItems(res.data);
      setEventId(res.event_id);
      closeHandler();
      router.push({
        pathname: "/trade-excel",
        query: {
          orderItems: JSON.stringify(res.data) || [],
          eventId: res.event_id,
        },
      });
    } catch (error) {
      console.log("Uploading error", error);
      toast.error("Failed to upload file. Please check the file format.");
    }
  };

  const closeHandler = () => {
    setToggle(false);
    setUploadedFileName("");
    setTradeExcelFile(null);
  };

  const handleDownload = () => {
    const link = document.createElement("a");
    link.href = "/Sample_File_Trade_With_Excel.xlsx";
    link.download = "Sample_File_Trade_With_Excel.xlsx";
    link.click();
  };

  return (
    <>
      {toggle && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center bg-slate-900/60 backdrop-blur-[2px] transition-all">
          <section className="relative w-full max-w-[480px] scale-100 transform overflow-hidden rounded-xl border border-slate-200 bg-white p-0 shadow-2xl transition-all">
            {/* Header */}
            <header className="flex items-center justify-between border-b border-slate-100 px-6 py-4">
              <div className="flex items-center gap-2">
                <FileSpreadsheet className="text-wealth-800" size={20} />
                <h2 className="text-lg font-bold tracking-tight text-slate-800">
                  Bulk Upload Orders
                </h2>
              </div>
              <button
                onClick={closeHandler}
                className="rounded-full p-2 text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-600"
                title="Close"
              >
                <X size={20} />
              </button>
            </header>

            {/* Main Content */}
            <main className="px-6 py-8">
              <div
                className={`group relative flex flex-col items-center justify-center rounded-xl border-2 border-dashed transition-all duration-300 ${
                  uploadedFileName
                    ? "border-wealth-800 bg-wealth-50/30"
                    : "border-slate-200 bg-slate-50/50 hover:border-wealth-700 hover:bg-wealth-50/20"
                }`}
                onDrop={handleDrop}
                onDragOver={handleDragOver}
                onClick={() => document.getElementById("excel-upload").click()}
                style={{ cursor: "pointer" }}
              >
                <div className="flex flex-col items-center py-10 text-center">
                  <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-wealth-100/50 text-wealth-800 transition-transform group-hover:scale-110">
                    <CloudUpload size={28} />
                  </div>
                  
                  {uploadedFileName ? (
                    <div className="px-4">
                      <p className="text-sm font-semibold text-wealth-900">
                        {uploadedFileName}
                      </p>
                      <p className="mt-1 text-xs text-wealth-700">File ready to upload</p>
                    </div>
                  ) : (
                    <>
                      <p className="px-4 text-base font-semibold text-slate-700">
                        Drag & drop file or <span className="text-wealth-800 underline underline-offset-4">Browse</span>
                      </p>
                      <p className="mt-2 text-sm text-slate-500">
                        Only <span className="font-medium text-slate-700">.xls</span> or <span className="font-medium text-slate-700">.xlsx</span> formats are supported
                      </p>
                    </>
                  )}
                </div>
                <input
                  type="file"
                  id="excel-upload"
                  accept=".xls,.xlsx"
                  className="hidden"
                  onChange={handleFileChange}
                />
              </div>

              {/* Sample Download */}
              <div className="mt-6 flex items-center justify-between rounded-lg bg-orange-50/40 p-3 border border-orange-100">
                <div className="flex items-center gap-3">
                  <div className="bg-white p-1.5 rounded border border-orange-200 shadow-sm">
                    <img src="../images/Excelfiles.svg" width={22} alt="Excel icon" />
                  </div>
                  <div className="text-left">
                    <p className="text-[11px] font-bold uppercase tracking-wider text-orange-800 opacity-60">Reference</p>
                    <p className="text-xs font-medium text-orange-900">Need a template for your orders?</p>
                  </div>
                </div>
                <button
                  onClick={handleDownload}
                  className="text-xs font-bold text-orange-700 underline underline-offset-4 hover:text-orange-900"
                >
                  Download Sample
                </button>
              </div>
            </main>

            {/* Footer */}
            <footer className="bg-slate-50/50 px-6 py-4">
              <button
                type="button"
                className="primary-button w-full rounded-xl py-3 text-sm font-bold uppercase tracking-widest text-white shadow-lg transition-transform active:scale-[0.98]"
                onClick={handleUpload}
              >
                Upload Files
              </button>
            </footer>
          </section>
        </div>
      )}
    </>
  );
}

export default memo(UploadExcelSheetModal);

