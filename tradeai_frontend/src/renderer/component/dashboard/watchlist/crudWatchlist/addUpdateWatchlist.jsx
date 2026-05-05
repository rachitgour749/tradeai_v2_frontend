import { toast } from "react-toastify";

import { CustomMultiValue } from "../order/orderComponents/helpers/customOptionReactSelect";
import { useGlobalContext } from "../../../../context/GlobalContext";
import { useState, useEffect } from "react";
import useFetchOptions from "../../../hooks/useFetchOption";
import { useDebounce } from "../../../hooks/useDebounce";
import {
  ExchangeShortName,
  ExchangeFullName,
  fullExchangeType,
} from "../../../../constant/constant";
import {
  addWatchlistDetails,
  createWatchlist,
} from "@services/transactions/transactions.service";
import CustomSelect from "../../../../layout/customSelect";

const customStyles = {
  menu: (base) => ({
    ...base,
    zIndex: 9999, // For extra safety
  }),
  menuList: (provided) => ({
    ...provided,
    maxHeight: "250px",
    overflowY: "auto",
  }),
  menuPortal: (provided) => ({
    ...provided,
    zIndex: 9999, // Ensure it's rendered on top of the modal
  }),
  option: (provided) => ({
    ...provided,
  }),
};

const AddUpdateWatchlist = ({ visible, setVisible, createUpdate }) => {
  const {
    loginData,
    watchlistMasterData,
    setWatchlistMasterData,
    selectedCurrentWatchlist,
    setSelectedCurrentWatchlist,
    selectedWatchlistSymbolData,
    setSelectedWatchlistSymbolData,
    getSymbolLtpHandler,
    registerSymbolForLiveData,
  } = useGlobalContext();

  const [searchValue, setSearchValue] = useState("");

  const exchangeType = "";
  const debouncedSearchTerm = useDebounce(searchValue, 800);
  const { optionData, setOptionData, loading, fetchOptions } =
    useFetchOptions(exchangeType);

  const [optDropdown, setOptDropdown] = useState([
    { label: "Select Symbol", value: "Select Symbol" },
  ]);
  const [watchlistCreds, setWatchlistCreds] = useState({
    watchlistName: "",
    watchlistSymbols: [],
  }); //contains a single watchlist name
  const [isSubmitDisabled, SetIsSubmitDisabled] = useState({
    watchlistName: true,
    symbolSelectedList: true,
  });
  const [loader, setLoader] = useState(false);
  const [isMount, setIsMount] = useState(false);

  useEffect(() => {
    SetIsSubmitDisabled((prev) => ({
      ...prev,
      watchlistName:
        createUpdate !== "create"
          ? false
          : watchlistCreds.watchlistName.trim()
            ? false
            : true,
      symbolSelectedList: watchlistCreds.watchlistSymbols?.length
        ? false
        : true,
    }));
  }, [watchlistCreds, createUpdate]);

  const closeHandler = () => {
    setVisible(false);
    setWatchlistCreds({
      watchlistName: "",
      watchlistSymbols: [],
    });
  };

  const createUpdateWatchlist = async () => {
    //adding newly created watchlist name
    //to get unique symbols

    if (!loginData.hasOwnProperty("user_id")) {
      toast.warn(`Please Login again`);
      return;
    }
    setLoader(true);

    const payload = {
      userId: loginData.user_id,
      watchlistName: watchlistCreds.watchlistName,
      isSelected: false,
    };

    try {
      let res = null;
      if (createUpdate == "create") {

        const watchlistExists = watchlistMasterData
          .map((item) => item.watchlistName.toLowerCase())
          .includes(watchlistCreds.watchlistName.toLowerCase());

        if (watchlistExists) {
          setVisible(false);
          setLoader(false);
          return toast.error(`Watchlist name already exists`);
        }
        res = (await createWatchlist(payload)) || null;
      }

      if (res) {
        let responseWatchlistDetails = [];
        setSelectedCurrentWatchlist(res);

        setWatchlistMasterData((prev) => [...prev, res]);
        for (let item of watchlistCreds.watchlistSymbols) {
          const watchlistDetails = {
            userId: loginData.user_id,
            watchlistId: res.watchlistId,
            symbolName: item.symbolName,
            symbolValue: item.value,
            exchange: item.Exch,
            exchangeType: item.ExchType,
            scripCode: item.Scripcode,
            lotSize: item.LotSize,
          };
          try {
            const resDetails = await addWatchlistDetails(watchlistDetails);
            responseWatchlistDetails.push(resDetails);
          } catch (error) {
            console.log("details error", error);
          }
        }
        const watchlistSymbolLtpData = await getSymbolLtpHandler(
          responseWatchlistDetails
        );
        setSelectedWatchlistSymbolData(watchlistSymbolLtpData || []);

        toast.success(`${watchlistCreds.watchlistName} Watchlist Created`);
      }

      if (createUpdate == "update") {
        let updateSymbolsDetails = [];
        let duplicateSymbols = [];
        for (let item of watchlistCreds.watchlistSymbols) {
          const watchlistDetails = {
            userId: loginData.user_id,
            watchlistId: selectedCurrentWatchlist.watchlistId,
            symbolName: item.symbolName,
            symbolValue: item.value,
            exchange: item.Exch,
            exchangeType: item.ExchType,
            scripCode: item.Scripcode,
            lotSize: item.LotSize,
          };
          const isExistsStocks = selectedWatchlistSymbolData.some(
            (elem) => elem["symbolName"] === item.symbolName
          );
          if (isExistsStocks) {
            duplicateSymbols.push(item.symbolName);
            continue;
          }
          try {
            const resDetails = await addWatchlistDetails(watchlistDetails);
            updateSymbolsDetails.push(resDetails);
          } catch (error) {
            console.log("details error", error);
          }
        }

        if (duplicateSymbols.length > 0) {
          setVisible(false);
          setLoader(false);
          toast.warn(
            `${duplicateSymbols.join(", ")} symbol${duplicateSymbols.length > 1 ? "s" : ""
            } already exist in Watchlist`
          );
        }

        if (updateSymbolsDetails.length) {
          const watchlistSymbolLtpData = await getSymbolLtpHandler(
            updateSymbolsDetails
          );

          const registerPayload = updateSymbolsDetails.map((item) => ({
            value: item.symbolName,
            Scripcode: +item.scripCode,
            Exch: ExchangeFullName[item.exchange],
            ExchType: fullExchangeType[item.exchangeType] || item.exchangeType,
          }));

          await registerSymbolForLiveData("register", registerPayload, true);
          setSelectedWatchlistSymbolData((prev) => [
            ...prev,
            ...watchlistSymbolLtpData,
          ]);
          toast.success(
            `Watchlist Symbol${updateSymbolsDetails.length > 1 ? "s" : ""
            } Added`
          );
        }
      }
    } catch (error) {
      console.log("create watchlist error", error);
    }
    setVisible(false);
    setLoader(false);
  };

  const handleInputChange = (inputValue) => {
    setSearchValue(inputValue);
  };

  useEffect(() => {
    if (debouncedSearchTerm?.trim()) {
      fetchOptions(debouncedSearchTerm);
    } else {
      setOptionData([]);
    }
  }, [debouncedSearchTerm]);

  useEffect(() => {
    if (!isMount) setIsMount(true);
  }, []);

  return (
    <>
      {visible && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
          <section className="w-full max-w-[450px] rounded-lg border border-slate-200 bg-white p-4 shadow-xl">
            <header className="mb-2 mt-0 flex items-center justify-between">
              <h4 className="text-lg font-semibold text-slate-900">
            {createUpdate == "create" ? "Create Watchlist" : "Add Symbols"}
              </h4>
              <button
                type="button"
                onClick={closeHandler}
                className="rounded px-2 py-1 text-slate-500 hover:bg-slate-100"
                aria-label="Close"
              >
                x
              </button>
            </header>
            <main>
          <div
            style={{ marginTop: "0px" }}
            className="width-100 flex-col watchlist-input-wrapper"
          >
            <label style={{ marginBottom: "5px" }}>Watchlist Name</label>
            <input
              className={`border-radius-8`}
              maxLength={41}
              placeholder="Watchlist Name"
              value={
                createUpdate == "create"
                  ? watchlistCreds.watchlistName
                  : `${selectedCurrentWatchlist?.watchlistName?.toUpperCase() || ""}`
              }
              disabled={createUpdate == "update"}
              onChange={(event) => {
                setWatchlistCreds((prev) => ({
                  ...prev,
                  watchlistName: event.target.value,
                }));
              }}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20 disabled:bg-slate-100"
            />
            {(watchlistCreds.watchlistName?.trim() === "" ||
              watchlistCreds.watchlistName.length > 40) &&
              createUpdate === "create" && (
                <div>
                  <small className="disable-text-color font-weight-500">
                    Watchlist name should be 1-40 characters long
                  </small>
                </div>
              )}
          </div>
          <div className="mt-3 flex-col">
            <label style={{ marginBottom: "5px" }}>Select Symbol</label>
            <div className="watchlistDropdown width-100">
              <div>
                <CustomSelect
                  onChange={(selectedSymbolList) => {
                    if (selectedSymbolList?.length === 0) {
                      setWatchlistCreds((prev) => ({
                        ...prev,
                        watchlistSymbols: [],
                      }));
                      return;
                    }

                    const customizedSymbolsArray = selectedSymbolList.map(
                      (symbol) => {
                        const {
                          Scripcode,
                          Exch,
                          ExchType,
                          label,
                          symbolName,
                          LotSize,
                        } = symbol;

                        return {
                          Scripcode: Scripcode,
                          label: `${label} (${Exch === "NSE"
                            ? "NSE"
                            : Exch === "BSE"
                              ? "BSE"
                              : Exch === "MCX"
                                ? "MCX"
                                : "NSE"
                            })`,
                          value: symbolName,
                          LotSize: LotSize,
                          ExchType: ExchType === "C" ? "CASH" : ExchType,
                          symbolName: label,
                          Exch: ExchangeShortName[Exch],
                        };
                      }
                    );

                    setWatchlistCreds((prev) => ({
                      ...prev,
                      watchlistSymbols: customizedSymbolsArray,
                    }));
                  }}
                  components={{
                    MultiValue: CustomMultiValue,
                  }}
                  maxMenuHeight={200}
                  isMulti={true}
                  placeholder="Select Symbol"
                  customStyles={customStyles}
                  exchangeType={""}
                />
              </div>
            </div>
          </div>
            </main>
            <footer className="mt-4 flex justify-end gap-2">
          <button
            type="button"
            className="secondary-button border-radius-8"
            onClick={() => {
              setVisible(false);
            }}
            className="secondary-button border-radius-8 px-4 py-2 text-sm font-medium"
          >
            Close
          </button>
          <button
            type="button"
            className={`${loader ||
              isSubmitDisabled.watchlistName ||
              isSubmitDisabled.symbolSelectedList
              ? `disable-button`
              : `primary-button`
              } border-radius-8`}
            disabled={
              loader ||
              isSubmitDisabled.watchlistName ||
              isSubmitDisabled.symbolSelectedList
            }
            onClick={() =>
              loader ||
                isSubmitDisabled.watchlistName ||
                isSubmitDisabled.symbolSelectedList
                ? undefined
                : createUpdateWatchlist()
            }
            className={`${loader ||
              isSubmitDisabled.watchlistName ||
              isSubmitDisabled.symbolSelectedList
              ? `disable-button`
              : `primary-button`
              } border-radius-8 px-4 py-2 text-sm font-medium`}
          >
            {loader ? (
              <span className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
            ) : (
              "Submit"
            )}
          </button>
            </footer>
          </section>
        </div>
      )}
    </>
  );
};

export default AddUpdateWatchlist;

