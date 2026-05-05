export default function EmailChecker(props) {
  const { emailCheckHandler } = props;
  const togglehandler = () => {
    props.setToggle(false);
    props.setOpen(!props.open);
  };

  if (!props.open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
      <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-6 shadow-xl">
        <div className="text-center">
          <img
            alt="email logo"
            src="https://static.vecteezy.com/system/resources/previews/020/009/601/original/email-and-mail-icon-black-free-png.png"
            width="70"
            height="70"
            className="mx-auto"
          />
          <h3 className="mt-4 text-xl font-semibold text-slate-900">
            Check Your Email
          </h3>
          <p className="mt-2 text-sm text-slate-600">
            {`We have sent you a one time password to ${props.email}. Proceed to login with the one time password.`}
          </p>
        </div>

        <div className="mt-5 flex justify-center">
          <button
            type="button"
            onClick={togglehandler}
            className="rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800"
          >
            Proceed to Login
          </button>
        </div>

        <p className="mt-4 text-center text-sm text-slate-600">
          Did not receive the email? Check your spam folder or{" "}
          <button
            type="button"
            onClick={emailCheckHandler}
            className="font-semibold text-teal-700 hover:text-teal-800"
          >
            Re-Send Email
          </button>
        </p>
      </div>
    </div>
  );
}

