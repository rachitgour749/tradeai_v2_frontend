import { useState } from "react";

const ConnectModal = ({
  connectVisible,
  setConnectVisible,
  resStatus,
  setResStatus,
  validSheet,
  setValidSheet,
  loadError,
  setLoadError,
}) => {
  const closeHandler = () => {
    setConnectVisible(false);
    setLoadError(false);
    setResStatus(true);
    setValidSheet(true);
  };

  const displayStatus = () => {
    if (!validSheet) {
      return "Please upload a valid excel sheet.";
    } else {
      if (resStatus) {
        return "Loading Clients...";
      } else {
        if (loadError) {
          return "There's some problem..";
        } else {
          return "Loaded Successfully!";
        }
      }
    }
  };

  if (!connectVisible) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
      <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-5 shadow-xl">
        <div className="flex items-center justify-center gap-3 text-sm text-slate-700">
          {resStatus ? (
            <span className="h-5 w-5 animate-spin rounded-full border-2 border-teal-700 border-t-transparent" />
          ) : null}
          <span>{displayStatus()}</span>
        </div>
        <div className="mt-4 flex justify-center">
          {!resStatus && (
            <button
              type="button"
              className="rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800 disabled:opacity-60"
              onClick={closeHandler}
              disabled={resStatus}
            >
              OK
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default ConnectModal;

