const SubmitModal = ({ submitVisible, setSubmitVisible }) => {
  const closeHandler = () => {
    setSubmitVisible(false);
  };

  if (!submitVisible) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
      <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-5 shadow-xl">
        <p className="text-center text-sm font-medium text-slate-800">
          Order Placed, Please check order book
        </p>
        <div className="mt-4 flex justify-center">
          <button
            type="button"
            onClick={closeHandler}
            className="rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};

export default SubmitModal;

