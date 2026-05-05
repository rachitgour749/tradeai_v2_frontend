export default function CustomOrderConfirmation({
  toggle,
  setToggle,
  closeHandler,
  submitHandler,
  headerText = `Order Confirmation`,
  subHeaderText = `Please confirm the order by clicking submit button`,
  submitBtnText = `Submit`,
  cancelBtnText = `Cancel`,
  isDisabledConfirm = false,
}) {
  if (!toggle) return null;

  return (
    <div
      className="fixed inset-0 z-[200] flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="custom-order-confirm-title"
    >
      <button
        type="button"
        className="absolute inset-0 bg-slate-900/40 backdrop-blur-md"
        aria-label="Dismiss"
        onClick={closeHandler}
      />
      <div className="relative z-10 w-full max-w-md overflow-hidden rounded-xl border border-slate-200 bg-cream-light shadow-xl">
        <header className="border-b border-slate-200 px-4 py-3">
          <h2
            id="custom-order-confirm-title"
            className="text-base font-semibold text-slate-900"
          >
            {headerText}
          </h2>
        </header>
        <div className="px-4 py-3 text-sm text-slate-700">{subHeaderText}</div>
        <footer className="flex flex-wrap justify-end gap-2 border-t border-slate-200 px-4 py-3">
          <button
            type="button"
            className="secondary-button border-radius-8 rounded-lg px-4 py-2 text-sm font-medium"
            onClick={setToggle}
          >
            {cancelBtnText}
          </button>
          <button
            type="button"
            className="primary-button border-radius-8 rounded-lg px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
            disabled={isDisabledConfirm}
            onClick={submitHandler}
          >
            {submitBtnText}
          </button>
        </footer>
      </div>
    </div>
  );
}

