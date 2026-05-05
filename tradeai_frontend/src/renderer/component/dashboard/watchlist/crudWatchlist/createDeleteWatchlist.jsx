import { useState } from "react";
import { AddNoteIcon } from "../AddNoteIcon";
import { toast } from "react-toastify";

import AddUpdateWatchlist from "./addUpdateWatchlist";
import { useGlobalContext } from "../../../../context/GlobalContext";
import DeleteWatchlist from "./deleteCurrentWatchlist";

const WatchListHeader = () => {
  const [visible, setVisible] = useState(false); //state for modal visibility
  const [createUpdate, setCreateUpdate] = useState(null); //flag to a function, which creates or updates a watchlist
  const {
    setSelectedWatchlist,
    watchlistMasterData,
    selectedCurrentWatchlist,
    setSelectedCurrentWatchlist,
  } = useGlobalContext();

  //to select wishlist from the loaded watchlist to dropdown button
  const selectWishList = (item) => {
    if (item.currentKey == "create") {
      setCreateUpdate("create");
      handler();
    } else {
      const selectedWatchlist = watchlistMasterData.find(
        (elem) => +elem.watchlistId === +item.currentKey
      );
      setSelectedCurrentWatchlist(selectedWatchlist);
    }
  };

  const setwatchlistSymbols = (watchlistname) => {
    setSelectedWatchlist(new Set([watchlistname]));
  };

  //open and close handler for the model
  const handler = () => setVisible(true);

  return (
    <>
      {/* modal for selecting watch list and their symbols */}
      <AddUpdateWatchlist
        visible={visible}
        setVisible={setVisible}
        createUpdate={createUpdate}
      />

      <div className="relative ml-6 w-full max-w-[260px]">
        <select
          className="w-full rounded-md border border-slate-300 bg-slate-50 px-3 py-2 text-sm text-slate-700 outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20"
          value={selectedCurrentWatchlist?.watchlistId ?? ""}
          onChange={(e) => {
            const value = e.target.value;
            if (value === "create") {
              setCreateUpdate("create");
              handler();
              return;
            }
            const selectedWatchlist = watchlistMasterData.find(
              (elem) => +elem.watchlistId === +value
            );
            setSelectedCurrentWatchlist(selectedWatchlist);
          }}
        >
          {!watchlistMasterData.length ? (
            <option value="">WatchList</option>
          ) : (
            <>
              {watchlistMasterData.map((item) => (
                <option key={item.watchlistId} value={item.watchlistId}>
                  {item.watchlistName}
                </option>
              ))}
            </>
          )}
          <option value="create">Create</option>
        </select>
      </div>
      <div className="w-4" />
      <div className="mr-1 flex justify-end">
        <DeleteWatchlist />

        {/* <Link auto flat onPress={handler} css={{marginLeft:"$4",marginRight:"$6",mt:"$2"}}>
      </Link> */}
        <div className="w-1" />
        <button
          type="button"
          className="mr-8 mt-2 rounded-md bg-teal-700 p-1 hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-50"
          onClick={() => {
            if (watchlistMasterData.length === 0) {
              toast.warn(`Please create the Watchlist.`);
              return;
            }
            setCreateUpdate("update");
            handler();
          }}
          disabled={watchlistMasterData.length === 0}
        >
          <img src="./images/Add_icon.svg" width={30} alt="add symbol" />
        </button>
      </div>
    </>
  );
};

export default WatchListHeader;

