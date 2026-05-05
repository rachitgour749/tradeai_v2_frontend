import { useGlobalContext } from "../../../../../context/GlobalContext";
import { useRouter } from "next/router";

const PlaceOrderModal = ({
  orderStat,
  orderStatVisible,
  setOrderStatVisible,
  successClient, //remove if orderReqStatusMessage works
  failClient, //remove if orderReqStatusMessage works
  orderReqStatusMessage,
}) => {
  const router = useRouter();
  const closeHandler = () => {
    router.push("/equity");
    setOrderStatVisible(false);
  };

  if (!orderStatVisible) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
      <div className="flex h-[160px] w-full max-w-[400px] flex-col items-center justify-center rounded-xl border border-slate-200 bg-white p-5 shadow-xl">
        {orderReqStatusMessage ? (
          <>
            <p className="text-center text-sm text-slate-700">{orderReqStatusMessage}</p>
            <button
              type="button"
              className="mt-4 rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800"
              onClick={closeHandler}
            >
              OK
            </button>
          </>
        ) : (
          <span className="h-6 w-6 animate-spin rounded-full border-2 border-teal-700 border-t-transparent" />
        )}
      </div>
    </div>
  );
};

export default PlaceOrderModal;

