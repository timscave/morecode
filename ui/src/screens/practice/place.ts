/*
 * Where you last were in a problem list, for as long as the page lives: the address (the set,
 * the filters and the topic, all in its query) and the list's scroll. Each subject's list has its
 * own place, by the list's pathname (`problemsPath`): Algorithms' when none is given. Problems in the sidebar always
 * leads to it, and so does a problem's "‹ Problems" (B1; docs/architecture/ui.md, "Problems"). The
 * open problem is remembered beside it (`lastOpened`).
 *
 * Read, write and clear are all there is, and a place is plain data, so that `shell/keptPlaces.ts`
 * can keep Algorithms' in storage (#364).
 */
import { useCallback, useMemo, useSyncExternalStore } from "react";
import { PROBLEMS } from "../../addresses";
import type { Api } from "../../api/client";
import { onPlaceChange, placeChanged } from "../placeChange";
import { problemsAddress } from "./address";

export interface PracticePlace {
  /** The address's query, `?…` or empty. */
  readonly search: string;
  /** The list's scroll, and the `listKey` of the list it belongs to. */
  readonly list: { readonly key: string; readonly scrollTop: number };
}

export const START: PracticePlace = {
  search: "",
  list: { key: "", scrollTop: 0 },
};

type Places = Readonly<Record<string, PracticePlace>>;
const last = new WeakMap<Api, Places>();

/** The place that was left, or the list with no filters. */
export const practicePlace = (api: Api, list: string = PROBLEMS): PracticePlace =>
  last.get(api)?.[list] ?? START;

/** Replaces the place. */
export const setPracticePlace = (api: Api, place: PracticePlace, list: string = PROBLEMS): void => {
  last.set(api, { ...last.get(api), [list]: place });
  placeChanged();
};

/** Changes a part of the place; the rest stays. */
export function rememberPractice(
  api: Api,
  change: Partial<PracticePlace>,
  list: string = PROBLEMS,
): void {
  setPracticePlace(api, { ...practicePlace(api, list), ...change }, list);
}

export const forgetPractice = (api: Api): void => {
  last.delete(api);
  placeChanged();
};

/** The list's scroll to return to: where it was left, if this is the same list. */
export const listScroll = (api: Api, key: string, pathname: string = PROBLEMS): number => {
  const { list } = practicePlace(api, pathname);
  return list.key === key ? list.scrollTop : 0;
};

/**
 * The list's address as it was left, for a link to it: read again when the place changes, and not
 * when only its scroll does (the list scrolls back by itself).
 */
export function useListAddress(api: Api): { pathname: string; search: string } {
  const search = useSyncExternalStore(onPlaceChange, () => practicePlace(api).search);
  return useMemo(() => problemsAddress(search), [search]);
}

/** The same for every list, by its pathname: for a row that leads to any subject's. */
export function useListAddresses(api: Api): (list: string) => { pathname: string; search: string } {
  // A string, so that a list that only scrolled changes nothing.
  const left = useSyncExternalStore(onPlaceChange, () =>
    JSON.stringify(Object.entries(last.get(api) ?? {}).map(([list, { search }]) => [list, search])),
  );
  return useCallback(
    (list) => {
      const searches = new Map(JSON.parse(left) as [string, string][]);
      return problemsAddress(searches.get(list) ?? "", list);
    },
    [left],
  );
}
