import { FactorScore, Position } from "./types";

export function hasVisiblePriceSource(priceDataSource?: string | null): boolean {
  return Boolean(priceDataSource);
}

export function isVisiblePosition(position: Position): boolean {
  if (position.action === "CASH" || position.action === "REMOVE") {
    return true;
  }
  return hasVisiblePriceSource(position.price_data_source);
}

export function isVisibleScore(score: FactorScore): boolean {
  return hasVisiblePriceSource(score.price_data_source);
}
