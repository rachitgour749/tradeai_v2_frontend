export default function LoadingModal(props) {
  const handleRouteEvent = () => {
    props.setShow(true);
  };
  return (
    <div>
      {props.toggle && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
          <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-6 shadow-xl">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-slate-900">Notification</h3>
              <span className="h-5 w-5 animate-spin rounded-full border-2 border-teal-700 border-t-transparent" />
            </div>

            <div className="mt-3">
              {props.formType !== "create-user" ? (
                <p className="text-sm text-slate-700">
                  A verification email has been sent to the registered email ID
                  of the user for completing the sign up process.
                </p>
              ) : (
                <p className="text-sm text-slate-700">
                  An email has been sent to your registered email id for
                  completing the sign up process.
                </p>
              )}
            </div>

            <div className="mt-5 flex justify-end">
              <button
                type="button"
                onClick={handleRouteEvent}
                className="rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800"
              >
                Ok
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

