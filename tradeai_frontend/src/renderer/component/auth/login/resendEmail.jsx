import { useState } from "react";
import { resendEmail } from "@services/auth/auth.service";
import { useEffect } from "react";

export default function ResendEmail(props) {
  const fetchData = async () => {
    await resendEmail(props.payload);
  };
  useEffect(() => {
    if (props.open) {
      fetchData();
    }
  }, [props.payload]);
  const handler = () => {
    props.setOpen(true);
  };
  const togglehandler = () => {
    props.setOpen(!props.open);
  };

  return (
    <div>
      <button
        type="button"
        onClick={handler}
        className="text-sm font-medium text-teal-700 hover:text-teal-800"
      >
        Resend email
      </button>

      {props.open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
          <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-6 shadow-xl">
            <div className="text-center">
              <img alt="email logo" src="email.png" width="70" height="70" className="mx-auto" />
              <h3 className="mt-4 text-xl font-semibold text-slate-900">
                Check Your Email
              </h3>
              <p className="mt-2 text-sm text-slate-600">
                We have sent you instruction for resetting password to your email i.e{" "}
                {props.payload.email}
              </p>
            </div>

            <div className="mt-5 flex flex-col items-center gap-2">
              <button
                type="button"
                className="w-full rounded-md border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
              >
                Open Email App
              </button>
              <button
                type="button"
                onClick={togglehandler}
                className="w-full rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800"
              >
                Skip, I&apos;ll confirm later
              </button>
            </div>

            <p className="mt-4 text-center text-sm text-slate-600">
              Did not receive the email? Check your spam folder or{" "}
              <button
                type="button"
                onClick={fetchData}
                className="font-semibold text-teal-700 hover:text-teal-800"
              >
                try again
              </button>
            </p>
          </div>
        </div>
      )}
    </div>
  );
}

