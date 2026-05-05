import { useRouter } from "next/router";
import { useState } from "react";

const licenseAgreement = [
  {
    header: `1. Purpose of the Software:-`,
    item: `The Software is a technology platform designed solely to facilitate trading in the Indian stock
markets using broker APIs. It is intended to provide convenience and efficiency to Users and does
not constitute financial or investment advice.`,
  },
  {
    header: `2. Non-Advisory Role:-`,
    item: `The Company is neither a registered investment advisor (RIA) nor a research analyst (RA) and does
not offer stock tips, recommendations, or investment advisory services.`,
  },
  {
    header: `3. User Responsibility and Risk Acknowledgment:-`,
    item: `Trading in the stock markets carries significant risks, including the potential for substantial losses.
The User acknowledges and accepts full responsibility for understanding these risks before placing
any order through the Software.`,
  },
  {
    header: `4. Limitation of Liability:-`,
    item: `The Company shall not be held liable for any losses, damages, or outcomes, financial or otherwise,
arising from the User’s use of the Software, including but not limited to trading decisions, software
errors, or any other unforeseen circumstances.`,
  },
  {
    header: `5. Performance Disclaimer:-`,
    item: `The performance of the Software depends on multiple factors, including the configuration of the
User’s system, the stability and speed of the User’s internet connection, and the responsiveness
of the broker’s API endpoints. The Company is not liable for any losses or adverse outcomes
resulting from issues with these factors.`,
  },
  {
    header: `6. Data Privacy and Security:-`,
    item: `The Company does not collect or store any API login credentials of Users. All login credentials are
stored locally on the User’s system. The User is solely responsible for maintaining the security and
confidentiality of such credentials.`,
  },
  {
    header: `7. Authorization and Consent:-`,
    item: `The User must ensure they have the appropriate authorization and approval from the owner(s) of
any trading account(s) accessed via the Software. The Company shall not be held responsible for
any disputes or claims arising from unauthorized access or use of third-party trading accounts.`,
  },
  {
    header: `8. No Warranty:-`,
    item: `The Software is provided “as is,” without any express or implied warranties, including but not
limited to warranties of merchantability, fitness for a particular purpose, or non-infringement.
`,
  },
  {
    header: `9. Third-Party Dependencies:-`,
    item: `The Software’s functionality relies on third-party broker APIs. The Company does not guarantee
the availability, accuracy, or performance of these APIs and is not responsible for any disruptions
or errors caused by them.
`,
  },
  {
    header: `10. User Accountability:-`,
    item: `The User agrees to use the Software responsibly and in compliance with applicable laws,
regulations, and broker terms. The Company shall not be held liable for any legal or regulatory
issues arising from the User’s actions.
`,
  },
  {
    header: `11. Indemnification:-`,
    item: `The User agrees to indemnify, defend, and hold harmless the Company, its affiliates, directors,
officers, and employees from any claims, liabilities, damages, or expenses arising from the User’s
use of the Software.
`,
  },
  {
    header: `12. Termination:-`,
    item: `The Company reserves the right to terminate or suspend access to the Software at its sole
discretion, without prior notice, if the User violates any terms of this Agreement.
`,
  },
  {
    header: `13. Governing Law and Jurisdiction:-`,
    item: `This Agreement shall be governed by and construed in accordance with the laws of India. Any
disputes arising under this Agreement shall be subject to the exclusive jurisdiction of the courts
located in Delhi, India. All legal issues are to be handled in no other city than Delhi.
`,
  },
  {
    header: `14. Copyright and Intellectual Property:-`,
    item: `Wealthwisers Technologies Private Limited holds exclusive copyright over the Software and all
related intellectual property. Unauthorized distribution, replication, or reverse engineering of the
Software is strictly prohibited.`,
  },
  {
    header: `15. Updates to the Agreement:-`,
    item: `The Company reserves the right to amend or update this Agreement at any time. Continued use
of the Software constitutes acceptance of the revised terms.`,
  },
  {
    header: `16. Acceptance of Terms:-`,
    item: `By installing, accessing, or using the Software, the User acknowledges that they have read,
understood, and agreed to the terms and conditions of this Agreement.`,
  },
];

export default function RiskModal(props) {
  const [agree, setAgree] = useState(false);
  const [message, setMessage] = useState("");
  const router = useRouter();
  const closeHandler = () => {
    if (!agree || agree) {
      sessionStorage.clear("hasVisited");
      router.push("/home");
    }

    props.setToggle(false);
  };
  const handlerAgree = () => {
    setAgree(!agree);
  };
  const SubmitHandler = () => {
    if (agree) {
      sessionStorage.setItem("hasVisited", "true");
      props.setToggle(false);
    } else {
      setMessage(
        "Please agree with terms and condition by clicking the checkbox"
      );
    }
  };

  return (
    <div>
      {props.toggle && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
          <div className="flex h-[88vh] w-full max-w-4xl flex-col rounded-xl border border-slate-200 bg-white shadow-xl">
            <header className="border-b border-slate-200 px-6 py-4">
              <h2 className="text-xl font-semibold text-slate-900">
                TradeAi1 Risk Disclosure and Agreement
              </h2>
              <p className="mt-1 text-sm text-slate-600">
                Welcome to TradeAi1, your stock market trading platform.
              </p>
            </header>

            <main className="flex-1 overflow-y-auto px-6 py-5">
              <p className="text-sm font-medium text-slate-800">
                This End User License Agreement (&quot;Agreement&quot;) is a legally
                binding document between Wealthwisers Technologies Private
                Limited (&quot;Company&quot;) and the user (&quot;User&quot;) of the software
                product TradeAI1 (&quot;Software&quot;). By installing, accessing, or
                using the Software, the User agrees to be bound by the terms and
                conditions set forth below. If the User does not agree, the User
                must immediately cease using the Software.
              </p>

              <div className="mt-4 space-y-3 text-sm text-slate-700">
                {licenseAgreement.map((elem, index) => (
                  <p key={`${index + 1}`}>
                    <span className="font-semibold">{elem.header} </span>
                    {elem.item}
                  </p>
                ))}
              </div>

              <p className="mt-4 text-sm text-slate-700">
                <span className="font-semibold">Acknowledgment and Acceptance:</span>{" "}
                By using TradeTezz, you acknowledge and understand the outlined
                risks. Accept full responsibility for trading decisions and
                potential losses. Seek independent financial advice before
                trading.
              </p>
              <p className="mt-2 text-sm font-semibold text-slate-800">
                Conclusion: This Agreement is a binding contract between you and
                TradeTezz. Refrain from using the platform if you disagree with
                the terms. TradeAi1 reserves the right to update or modify this
                Agreement.
              </p>
            </main>

            <footer className="border-t border-slate-200 px-6 py-4">
              <label className="inline-flex items-center gap-2 text-sm font-medium text-slate-800">
                <input
                  type="checkbox"
                  checked={agree}
                  onChange={handlerAgree}
                  className="h-4 w-4 rounded border-slate-300 text-teal-700 focus:ring-teal-700"
                />
                Agree
              </label>
              {!agree && message ? (
                <p className="mt-2 text-sm text-red-600">{message}</p>
              ) : null}

              <div className="mt-4 flex justify-end gap-2">
                <button
                  type="button"
                  className="rounded-md border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
                  onClick={closeHandler}
                >
                  Cancel
                </button>
                <button
                  type="button"
                  className="rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800"
                  onClick={SubmitHandler}
                >
                  Submit
                </button>
              </div>
            </footer>
          </div>
        </div>
      )}
    </div>
  );
}

