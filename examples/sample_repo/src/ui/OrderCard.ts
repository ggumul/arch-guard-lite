import { query } from "../db/client";

export function loadOrder(id: string) {
  return query(id);
}
