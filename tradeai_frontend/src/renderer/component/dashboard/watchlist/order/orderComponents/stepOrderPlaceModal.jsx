import { useRef, useState } from "react";
import { useGlobalContext } from "../../../../../context/GlobalContext";
import Multiselect from "multiselect-react-dropdown";

const navigate = (currentStep, setCurrentStep, clicked) => {
  if (clicked == "next") {
    if (currentStep == "symbol") {
      setCurrentStep("clients/groups");
    } else if (currentStep == "clients/groups") {
      setCurrentStep("uploadClients");
    }
  }

  if (clicked == "prev") {
    if (currentStep == "clients/groups") {
      setCurrentStep("symbol");
    } else if (currentStep == "uploadClients") {
      setCurrentStep("clients/groups");
    }
  }
};

const StepOrderPlaceModal = ({ apiBody, setPlaceOrderVisible }) => {
  const [currentStep, setCurrentStep] = useState("symbol");
  const [bulkManual, setBulkManual] = useState("bulk");
  const submitRef = useRef(false);
  const {
    setSelectedSymbol,
    selectedValueSymbol,
    symbolNames,
    setSingleLtp,
    switch_GpCl,
    setswitch_GpCl,
    clients,
    setSymbolApi,
    addDynamicInputs,
    handleFileChange,
    selectedValueGroup,
    selectedGroup,
    groupClients,
    setSelectedGroup,
    addClients,
    stepOrderVisible,
    setStepOrderVisible,
    allSymbols,
  } = useGlobalContext();

  const closeHandler = () => {
    setStepOrderVisible(false);
    setCurrentStep("symbol");
    setBulkManual("bulk");
    if (!submitRef.current) {
      setSelectedSymbol(new Set(["Symbol"]));
      setSingleLtp(null);
    }
    submitRef.current = false;
  };

  const resolveSymbolObject = (label) => {
    const list = allSymbols?.current;
    if (!Array.isArray(list)) return null;
    return list.find((s) => s.label === label) || null;
  };

  const clientComponent = () => {
    return (
      <Multiselect
        isObject={false}
        onKeyPressFn={function noRefCheck() {}}
        onRemove={function noRefCheck() {}}
        onSearch={function noRefCheck() {}}
        onSelect={(item) => {
          clients.current["selectedClients"] = item;
          apiBody.current = {
            ...apiBody.current,
            ...{ clients: item },
          };
        }}
        options={clients.current["clients"]}
        placeholder="Select clients"
      />
    );
  };

  const selectedGroupKey =
    Array.isArray(selectedGroup) && selectedGroup.length
      ? selectedGroup[0]
      : typeof selectedGroup?.values === "function"
        ? [...selectedGroup][0]
        : selectedValueGroup || "";

  const groupComponent = () => {
    const keys = Object.keys(groupClients.current || {});
    return (
      <select
        className="min-w-[200px] rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm outline-none focus:border-teal-700 focus:ring-1 focus:ring-teal-700/25"
        value={selectedGroupKey || ""}
        onChange={(e) => {
          const v = e.target.value;
          setSelectedGroup([v]);
        }}
      >
        <option value="">{selectedValueGroup || "Select group"}</option>
        {keys.map((item) => (
          <option key={item} value={item}>
            {item}
          </option>
        ))}
      </select>
    );
  };

  const groupClientComponent = () => {
    return (
      <>
        {bulkManual == "bulk" ? (
          <div>
            <div className="flex items-center justify-between">
              <div className="pr-2.5">
                <div className="w-[60px] rounded-lg bg-white p-2 shadow-sm">
                  <label className="cursor-pointer">
                    <img src="images/csv.svg" width={40} alt="Upload CSV" />
                    <input
                      type="file"
                      onChange={handleFileChange}
                      id="TT"
                      name="OrderFile"
                      accept=".xlsx"
                      hidden
                      value={""}
                    />
                  </label>
                </div>
              </div>
            </div>
          </div>
        ) : null}
        {bulkManual == "manual"
          ? switch_GpCl == "client"
            ? clientComponent()
            : groupComponent()
          : null}
      </>
    );
  };

  const submit = () => {
    submitRef.current = true;

    if (switch_GpCl == "client" && bulkManual == "manual") {
      addDynamicInputs();
    } else if (switch_GpCl == "group" && bulkManual == "manual") {
      addClients();
    }
    setStepOrderVisible(false);
    setPlaceOrderVisible(true);
    setCurrentStep("symbol");
    setBulkManual("bulk");
  };

  const radioRow = "inline-flex cursor-pointer items-center gap-2 rounded-full border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-800";

  const currentComponent = (currentStep) => {
    switch (currentStep) {
      case "symbol":
        return (
          <div className="flex justify-center px-2">
            <select
              className="w-full max-w-md rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm outline-none focus:border-teal-700 focus:ring-1 focus:ring-teal-700/25"
              value={
                selectedValueSymbol === "Symbol" ? "" : selectedValueSymbol
              }
              onChange={(e) => {
                const sym = resolveSymbolObject(e.target.value);
                if (sym) setSymbolApi(sym);
              }}
            >
              <option value="">
                {selectedValueSymbol === "Symbol"
                  ? "Choose symbol"
                  : selectedValueSymbol}
              </option>
              {(symbolNames.current || []).map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </div>
        );
      case "clients/groups":
        return (
          <div className="flex flex-wrap justify-center gap-3 px-2">
            <label className={radioRow}>
              <input
                type="radio"
                name="step-cg"
                value="client"
                checked={switch_GpCl === "client"}
                onChange={() => setswitch_GpCl("client")}
                className="accent-teal-700"
              />
              Clients
            </label>
            <label className={radioRow}>
              <input
                type="radio"
                name="step-cg"
                value="group"
                checked={switch_GpCl === "group"}
                onChange={() => setswitch_GpCl("group")}
                className="accent-teal-700"
              />
              Group
            </label>
            <label className={radioRow}>
              <input
                type="radio"
                name="step-cg"
                value="both"
                checked={switch_GpCl === "both"}
                onChange={() => setswitch_GpCl("both")}
                className="accent-teal-700"
              />
              Both
            </label>
          </div>
        );
      case "uploadClients":
        return (
          <div className="px-2">
            <div className="flex flex-wrap justify-center gap-3">
              <label className={radioRow}>
                <input
                  type="radio"
                  name="step-bulk"
                  value="bulk"
                  checked={bulkManual === "bulk"}
                  onChange={() => setBulkManual("bulk")}
                  className="accent-teal-700"
                />
                Bulk
              </label>
              <label className={radioRow}>
                <input
                  type="radio"
                  name="step-bulk"
                  value="manual"
                  checked={bulkManual === "manual"}
                  onChange={() => setBulkManual("manual")}
                  className="accent-teal-700"
                />
                Manual
              </label>
            </div>
            <div className="mt-4 flex justify-around">{groupClientComponent()}</div>
          </div>
        );
      default:
        return null;
    }
  };

  if (!stepOrderVisible) return null;

  return (
    <div
      className="fixed inset-0 z-[190] flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="step-order-title"
    >
      <div
        className="pointer-events-none absolute inset-0 bg-slate-900/40 backdrop-blur-sm"
        aria-hidden
      />
      <div
        className="relative z-10 flex max-h-[85vh] w-full max-w-lg flex-col overflow-hidden rounded-xl border border-slate-200 bg-cream-light shadow-xl"
        style={{ minHeight: "50vh" }}
      >
        <div className="flex items-center justify-between border-b border-slate-200 px-3 py-2">
          <h2 id="step-order-title" className="text-sm font-semibold text-slate-800">
            Place order — steps
          </h2>
          <button
            type="button"
            className="rounded-lg px-2 py-1 text-lg leading-none text-slate-500 hover:bg-slate-100"
            onClick={closeHandler}
            aria-label="Close dialog"
          >
            ×
          </button>
        </div>
        <div className="flex-1 overflow-y-auto px-4 py-3">
          <div className="flex justify-center">
            <div className="rounded-lg border border-slate-200 bg-white p-3 shadow-sm">
              <div className="flex flex-wrap justify-center gap-2 text-center text-sm font-medium text-slate-700">
                <span
                  className={
                    currentStep === "symbol"
                      ? "text-teal-800 underline decoration-teal-700"
                      : ""
                  }
                >
                  Symbol
                </span>
                <span className="text-slate-300">|</span>
                <span
                  className={
                    currentStep === "clients/groups"
                      ? "text-teal-800 underline decoration-teal-700"
                      : ""
                  }
                >
                  Clients/Groups
                </span>
                <span className="text-slate-300">|</span>
                <span
                  className={
                    currentStep === "uploadClients"
                      ? "text-teal-800 underline decoration-teal-700"
                      : ""
                  }
                >
                  Upload Clients
                </span>
              </div>
            </div>
          </div>
          <div className="mt-6">{currentComponent(currentStep)}</div>
        </div>
        <footer className="flex flex-wrap justify-between gap-2 border-t border-slate-200 px-4 py-3">
          <button
            type="button"
            className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-40"
            disabled={currentStep == "symbol"}
            onClick={() => navigate(currentStep, setCurrentStep, "prev")}
          >
            Prev
          </button>
          <button
            type="button"
            className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
            style={{
              display: currentStep == "uploadClients" ? "none" : "inline-flex",
            }}
            onClick={() => navigate(currentStep, setCurrentStep, "next")}
          >
            Next
          </button>
          <button
            type="button"
            className="rounded-lg bg-teal-700 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-800"
            style={{
              display: currentStep !== "uploadClients" ? "none" : "inline-flex",
            }}
            onClick={() => submit()}
          >
            Submit
          </button>
        </footer>
      </div>
    </div>
  );
};

export default StepOrderPlaceModal;

