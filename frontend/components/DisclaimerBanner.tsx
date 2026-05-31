export function DisclaimerBanner() {
  return (
    <div className="panel border-warn bg-warnSoft px-5 py-4 text-sm text-warn">
      <p className="font-semibold">
        This app implements a Porterhouse-inspired large-cap momentum and quality model using transparent public rules.
        It does not replicate, license, or claim access to Ritholtz Wealth Management, Franklin Templeton, Canvas, or
        O&apos;Shaughnessy Asset Management proprietary models, holdings, tax rules, or client-specific SMA logic.
      </p>
      <p className="mt-2">
        Educational and research tool only. Not financial advice. No investment recommendation is made. Always consult
        a qualified financial adviser before making investment decisions.
      </p>
    </div>
  );
}

