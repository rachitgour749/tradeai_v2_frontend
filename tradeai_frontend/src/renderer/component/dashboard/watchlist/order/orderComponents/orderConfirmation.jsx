export default function Confirmation(props) {
  const closeHandlerConfirmation = (action) => {
    // this toggle will close the model , you can bind it to cancel button as well
    props.setConfirmationToggle(false);
    //for main place order screen
    if (action == "placeOrder") {
      props.closeHandler();
    }
  };
  if (!props.confirmationToggle) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
      <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-5 shadow-xl">
        <h3 className="text-lg font-semibold text-slate-900">Order Confirmation</h3>
        <p className="mt-2 text-sm text-slate-700">
          Please confirm the order by clicking submit button
        </p>
        <div className="mt-5 flex justify-end gap-2">
          <button
            type="button"
            className="rounded-md border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
            onClick={() => closeHandlerConfirmation("cancel")}
          >
            Cancel
          </button>
          <button
            type="button"
            className="rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800"
            onClick={() => {
              props.placeOrder();
              closeHandlerConfirmation("placeOrder");
            }}
          >
            Submit
          </button>
        </div>
      </div>
    </div>
  );
}

