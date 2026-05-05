import { useGlobalContext } from "../../../../context/GlobalContext";
import { deleteWatchlist } from "@services/transactions/transactions.service";

const DeleteWatchlist = () => {
  const {
    selectedCurrentWatchlist,
    setSelectedCurrentWatchlist,
    setWatchlistMasterData,
    setSelectedWatchlistSymbolData,
  } = useGlobalContext();

  const deleteWatchlistHandler = async () => {
    try {
      if (
        selectedCurrentWatchlist &&
        Object.keys(selectedCurrentWatchlist).length
      ) {
        await deleteWatchlist(selectedCurrentWatchlist?.watchlistId);

        setWatchlistMasterData((prev) => {
          const updatedData = prev.filter(
            (item) => item.watchlistId !== selectedCurrentWatchlist?.watchlistId
          );

          if (!!updatedData.length) {
            const deletedIndex = prev.findIndex(
              (item) =>
                item.watchlistId === selectedCurrentWatchlist?.watchlistId
            );

            const nextIndex =
              deletedIndex < updatedData.length ? deletedIndex : 0;

            setSelectedCurrentWatchlist(updatedData[nextIndex]);
          } else {
            setSelectedCurrentWatchlist(null);
            setSelectedWatchlistSymbolData([]);
          }
          return updatedData;
        });
      }
    } catch (error) {
      console.log("delete watchlist error", error);
    }
  };

  return (
    <>
      <button
        type="button"
        className="ml-4 mt-1 h-auto w-auto bg-transparent disabled:cursor-not-allowed disabled:opacity-50"
        disabled={!Boolean(selectedCurrentWatchlist)}
        onClick={deleteWatchlistHandler}
      >
        <img
          src="./images/icons8-delete 1.svg"
          width={34}
          style={{ objectFit: "fill", marginTop: "-2px" }}
          alt="delete watchlist"
        />
      </button>
    </>
  );
};

export default DeleteWatchlist;

