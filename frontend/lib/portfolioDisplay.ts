export function actionDisplay(action: string): string {
  return action;
}

export function actionTooltip(action: string): string {
  switch (action) {
    case "ADD":
      return "The model newly added this stock in the latest rebalance. In model terms, it now wants to own it.";
    case "KEEP":
      return "The model already owned this stock and kept it in the latest rebalance.";
    case "REMOVE":
      return "The model dropped this stock in the latest rebalance. In model terms, it no longer wants to own it.";
    case "CASH":
      return "The model left this portion uninvested and parked it in the cash proxy, currently SGOV.";
    default:
      return "Action taken by the model in the latest rebalance.";
  }
}
