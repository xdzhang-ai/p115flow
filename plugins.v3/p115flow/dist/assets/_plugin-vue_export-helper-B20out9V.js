const __mfPromiseGlobalKey = "__mf_init__virtual:mf:__mfe_internal__P115Flow__mf_owner__9228325393399__mf_v__runtimeInit__mf_v__.js__";
let __mfPromiseState = globalThis[__mfPromiseGlobalKey];
if (!__mfPromiseState) {
  let initResolve, initReject;
  const initPromise = new Promise((re, rj) => {
    initResolve = re;
    initReject = rj;
  });
  __mfPromiseState = globalThis[__mfPromiseGlobalKey] = {
    initPromise,
    initResolve,
    initReject,
  };
  
}
const initPromise = __mfPromiseState.initPromise;

    
const __mfCacheGlobalKey = "__mf_module_cache__";
globalThis[__mfCacheGlobalKey] ||= { share: {}, remote: {} };
globalThis[__mfCacheGlobalKey].share ||= {};
globalThis[__mfCacheGlobalKey].remote ||= {};
const __mfModuleCache = globalThis[__mfCacheGlobalKey];
const __mfTrackPendingShareLoad = (promise) => {
  const pendingShareLoads = (__mfModuleCache.pendingShareLoads ||= []);
  pendingShareLoads.push(promise);
  const cleanup = () => {
    const index = pendingShareLoads.indexOf(promise);
    if (index !== -1) pendingShareLoads.splice(index, 1);
  };
  void promise.then(cleanup, cleanup);
  return promise;
};
for (const __mfShareKey of Object.keys(__mfModuleCache.share)) {
  if (__mfShareKey.startsWith("default:")) {
    const __mfLegacyShareKey = __mfShareKey.slice("default:".length);
    if (__mfModuleCache.share[__mfLegacyShareKey] === undefined) {
      __mfModuleCache.share[__mfLegacyShareKey] = __mfModuleCache.share[__mfShareKey];
    }
  } else if (!__mfShareKey.includes(":")) {
    const __mfDefaultShareKey = "default:" + __mfShareKey;
    if (__mfModuleCache.share[__mfDefaultShareKey] === undefined) {
      __mfModuleCache.share[__mfDefaultShareKey] = __mfModuleCache.share[__mfShareKey];
    }
  }
}
          const __mfReadSharedCache = (cache, descriptor) => {
            const value = cache[descriptor.canonical];
            if (value !== undefined) return value;
            const aliases = descriptor.aliases || [];
            for (const alias of aliases) {
              if (!Object.prototype.hasOwnProperty.call(cache, alias)) continue;
              const aliasValue = cache[alias];
              if (aliasValue !== undefined) {
                cache[descriptor.canonical] = aliasValue;
                return aliasValue;
              }
            }
            return undefined;
          };
          const __mfSharedCacheListenersKey = Symbol.for("module-federation.shared-cache-listeners");
          const __mfGetSharedCacheListeners = (cache) => {
            let listeners = cache[__mfSharedCacheListenersKey];
            if (listeners === undefined) {
              listeners = Object.create(null);
              Object.defineProperty(cache, __mfSharedCacheListenersKey, {
                value: listeners,
                enumerable: false,
                configurable: false,
                writable: false
              });
            }
            return listeners;
          };
          const __mfSubscribeSharedCache = (cache, descriptor, listener) => {
            const listeners = __mfGetSharedCacheListeners(cache);
            (listeners[descriptor.canonical] ||= new Set()).add(listener);
          };
    let __mf_0;
    let __mf_1;
    let __mf_2;
    let __mf_3;
    let __mf_4;
    let __mf_5;
    let __mf_6;
    let __mf_7;
    let __mf_8;
    let __mf_9;
    let __mf_10;
    let __mf_11;
    let __mf_12;
    let __mf_13;
    let __mf_14;
    let __mf_15;
    let __mf_16;
    let __mf_17;
    let __mf_18;
    let __mf_19;
    let __mf_20;
    let __mf_21;
    let __mf_22;
    let __mf_23;
    let __mf_24;
    let __mf_25;
    let __mf_26;
    let __mf_27;
    let __mf_28;
    let __mf_29;
    let __mf_30;
    let __mf_31;
    let __mf_32;
    let __mf_33;
    let __mf_34;
    let __mf_35;
    let __mf_36;
    let __mf_37;
    let __mf_38;
    let __mf_39;
    let __mf_40;
    let __mf_41;
    let __mf_42;
    let __mf_43;
    let __mf_44;
    let __mf_45;
    let __mf_46;
    let __mf_47;
    let __mf_48;
    let __mf_49;
    let __mf_50;
    let __mf_51;
    let __mf_52;
    let __mf_53;
    let __mf_54;
    let __mf_55;
    let __mf_56;
    let __mf_57;
    let __mf_58;
    let __mf_59;
    const __mfApplyHostProvidedExports = (exportModule) => {
      __mf_0 = exportModule["Transition"];
      __mf_1 = exportModule["TransitionGroup"];
      __mf_2 = exportModule["createApp"];
      __mf_3 = exportModule["render"];
      __mf_4 = exportModule["vModelText"];
      __mf_5 = exportModule["vShow"];
      __mf_6 = exportModule["withModifiers"];
      __mf_7 = exportModule["effectScope"];
      __mf_8 = exportModule["isRef"];
      __mf_9 = exportModule["markRaw"];
      __mf_10 = exportModule["onScopeDispose"];
      __mf_11 = exportModule["reactive"];
      __mf_12 = exportModule["readonly"];
      __mf_13 = exportModule["ref"];
      __mf_14 = exportModule["shallowRef"];
      __mf_15 = exportModule["toRaw"];
      __mf_16 = exportModule["toRef"];
      __mf_17 = exportModule["toRefs"];
      __mf_18 = exportModule["unref"];
      __mf_19 = exportModule["camelize"];
      __mf_20 = exportModule["capitalize"];
      __mf_21 = exportModule["toDisplayString"];
      __mf_22 = exportModule["Comment"];
      __mf_23 = exportModule["Fragment"];
      __mf_24 = exportModule["Teleport"];
      __mf_25 = exportModule["Text"];
      __mf_26 = exportModule["cloneVNode"];
      __mf_27 = exportModule["computed"];
      __mf_28 = exportModule["createBlock"];
      __mf_29 = exportModule["createCommentVNode"];
      __mf_30 = exportModule["createElementBlock"];
      __mf_31 = exportModule["createElementVNode"];
      __mf_32 = exportModule["createTextVNode"];
      __mf_33 = exportModule["createVNode"];
      __mf_34 = exportModule["defineComponent"];
      __mf_35 = exportModule["getCurrentInstance"];
      __mf_36 = exportModule["h"];
      __mf_37 = exportModule["inject"];
      __mf_38 = exportModule["isVNode"];
      __mf_39 = exportModule["mergeProps"];
      __mf_40 = exportModule["nextTick"];
      __mf_41 = exportModule["onActivated"];
      __mf_42 = exportModule["onBeforeMount"];
      __mf_43 = exportModule["onBeforeUnmount"];
      __mf_44 = exportModule["onBeforeUpdate"];
      __mf_45 = exportModule["onDeactivated"];
      __mf_46 = exportModule["onMounted"];
      __mf_47 = exportModule["onUnmounted"];
      __mf_48 = exportModule["onUpdated"];
      __mf_49 = exportModule["openBlock"];
      __mf_50 = exportModule["provide"];
      __mf_51 = exportModule["renderList"];
      __mf_52 = exportModule["resolveComponent"];
      __mf_53 = exportModule["resolveDirective"];
      __mf_54 = exportModule["resolveDynamicComponent"];
      __mf_55 = exportModule["warn"];
      __mf_56 = exportModule["watch"];
      __mf_57 = exportModule["watchEffect"];
      __mf_58 = exportModule["withCtx"];
      __mf_59 = exportModule["withDirectives"];
      exportModule.default ?? exportModule;
    };
    let exportModule = __mfReadSharedCache(__mfModuleCache.share, {"canonical":"default:vue@3.5.47","aliases":["vue@3.5.47"]});
    if (exportModule === undefined) {
      __mfSubscribeSharedCache(__mfModuleCache.share, {"canonical":"default:vue@3.5.47"}, (mod) => {
        exportModule = mod;
        __mfApplyHostProvidedExports(mod);
      });
      __mfTrackPendingShareLoad(initPromise.then(() => {
        exportModule = __mfReadSharedCache(__mfModuleCache.share, {"canonical":"default:vue@3.5.47","aliases":["vue@3.5.47"]});
        // A share init() left to its dynamic import is normally bridged before that import runs;
        // bridge it here when this wrapper is reached another way.
        if (exportModule === undefined && typeof __mfPromiseState.loadLazyShares === "function") {
          return __mfPromiseState.loadLazyShares(["vue"]).then(() => {
            exportModule = __mfReadSharedCache(__mfModuleCache.share, {"canonical":"default:vue@3.5.47","aliases":["vue@3.5.47"]});
          });
        }
      }).then(() => {
        if (exportModule === undefined) {
          throw new Error("[Module Federation] Shared module vue was imported before federation bootstrap finished.");
        }
        __mfApplyHostProvidedExports(exportModule);
      }));
    } else {
      __mfApplyHostProvidedExports(exportModule);
    }

const _export_sfc = (sfc, props) => {
  const target = sfc.__vccOpts || sfc;
  for (const [key, val] of props) {
    target[key] = val;
  }
  return target;
};

export { __mf_4 as $, __mf_46 as A, __mf_45 as B, __mf_41 as C, __mf_10 as D, __mf_7 as E, __mf_15 as F, __mf_1 as G, __mf_0 as H, __mf_39 as I, __mf_8 as J, __mf_16 as K, __mf_42 as L, __mf_40 as M, __mf_59 as N, __mf_53 as O, __mf_5 as P, __mf_48 as Q, __mf_25 as R, __mf_54 as S, __mf_9 as T, __mf_24 as U, __mf_26 as V, __mf_47 as W, __mf_44 as X, __mf_6 as Y, __mf_21 as Z, __mf_13 as _, __mf_52 as a, __mf_3 as a0, __mf_2 as a1, _export_sfc as a2, __mf_30 as a3, __mf_29 as a4, __mf_51 as a5, __mf_31 as a6, __mf_49 as b, __mf_28 as c, __mf_58 as d, __mf_33 as e, __mf_32 as f, __mf_11 as g, __mf_27 as h, __mf_57 as i, __mf_17 as j, __mf_14 as k, __mf_23 as l, __mf_20 as m, __mf_18 as n, __mf_38 as o, __mf_22 as p, __mf_55 as q, __mf_35 as r, __mf_37 as s, __mf_50 as t, __mf_34 as u, __mf_36 as v, __mf_19 as w, __mf_43 as x, __mf_56 as y, __mf_12 as z };
