export default function CommonConfirmationModal({
  isOpen, // boolean: modal open state
  handleClose, // function: called on cancel/close
  handleConfirm, // function: called on confirm action
  title = "Order Confirmation", // string: modal title
  message = "Are you sure?", // string: modal message
  confirmText = "Submit", // string: confirm button text
  cancelText = "Cancel", // string: cancel button text
  confirmProps = {}, // optional props for confirm button
  cancelProps = {}, // optional props for cancel button
}) {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
      <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-5 shadow-xl">
        <h3 className="text-lg font-semibold text-slate-900">{title}</h3>
        <p className="mt-2 text-sm text-slate-700">{message}</p>
        <div className="mt-5 flex justify-end gap-2">
          <button
            type="button"
            className="rounded-md border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
            onClick={() => handleClose()}
            {...cancelProps}
          >
            {cancelText}
          </button>
          <button
            type="button"
            className="rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800"
            onClick={() => handleConfirm()}
            {...confirmProps}
          >
            {confirmText}
          </button>
        </div>
      </div>
    </div>
  );
}

