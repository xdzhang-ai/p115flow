const __mfPromiseGlobalKey = "__mf_init__virtual:mf:__mfe_internal__P115Flow__mf_owner__247737586720625__mf_v__runtimeInit__mf_v__.js__";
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
      __mf_31 = exportModule["createTextVNode"];
      __mf_32 = exportModule["createVNode"];
      __mf_33 = exportModule["defineComponent"];
      __mf_34 = exportModule["getCurrentInstance"];
      __mf_35 = exportModule["h"];
      __mf_36 = exportModule["inject"];
      __mf_37 = exportModule["isVNode"];
      __mf_38 = exportModule["mergeProps"];
      __mf_39 = exportModule["nextTick"];
      __mf_40 = exportModule["onActivated"];
      __mf_41 = exportModule["onBeforeMount"];
      __mf_42 = exportModule["onBeforeUnmount"];
      __mf_43 = exportModule["onBeforeUpdate"];
      __mf_44 = exportModule["onDeactivated"];
      __mf_45 = exportModule["onMounted"];
      __mf_46 = exportModule["onUnmounted"];
      __mf_47 = exportModule["onUpdated"];
      __mf_48 = exportModule["openBlock"];
      __mf_49 = exportModule["provide"];
      __mf_50 = exportModule["renderList"];
      __mf_51 = exportModule["resolveComponent"];
      __mf_52 = exportModule["resolveDirective"];
      __mf_53 = exportModule["resolveDynamicComponent"];
      __mf_54 = exportModule["warn"];
      __mf_55 = exportModule["watch"];
      __mf_56 = exportModule["watchEffect"];
      __mf_57 = exportModule["withCtx"];
      __mf_58 = exportModule["withDirectives"];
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

const _hoisted_1 = { class: "p115-config" };
const _hoisted_2 = {
  key: 0,
  class: "text-caption text-medium-emphasis"
};


const _sfc_main = {
  __name: 'Config',
  props: {
  initialConfig: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
},
  emits: ['save', 'close'],
  setup(__props, { emit: __emit }) {

const props = __props;
const emit = __emit;

const tabs = [
  { key: 'basic', title: '基础', icon: 'mdi-cog-outline' },
  { key: 'search', title: '搜索', icon: 'mdi-magnify' },
  { key: 'netdisk', title: '网盘', icon: 'mdi-cloud-outline' },
  { key: 'strm', title: 'STRM', icon: 'mdi-file-link-outline' },
];

const tab = __mf_13('basic');
const saving = __mf_13(false);
const error = __mf_13(null);
const showCookie = __mf_13(false);

const defaultConfig = {
  enabled: true,
  notify: false,
  cron: '0 */2 * * *',
  dry_run: false,
  pansou_url: '',
  pansou_channels: [],
  pansou_result_limit: 30,
  pansou_timeout: 45,
  quality_prefer: ['4K', '1080P'],
  strict_quality: false,
  p115_cookie: '',
  transfer_root: '/电影',
  enable_offline: true,
  max_transfer_per_run: 3,
  strm_local_root: '/library',
  path_mappings: '',
  moviepilot_address: '',
  mediaserver_name: '',
};

const config = __mf_11({ ...defaultConfig });
const mappings = __mf_13([]);

function loadFrom(initial) {
  Object.keys(defaultConfig).forEach((key) => {
    if (initial && key in initial && initial[key] !== null && initial[key] !== undefined) {
      config[key] = Array.isArray(defaultConfig[key])
        ? (Array.isArray(initial[key]) ? [...initial[key]] : String(initial[key] || '').split(',').map(s => s.trim()).filter(Boolean))
        : initial[key];
    }
  });
  // 映射：优先读 mapping_N，回退旧 path_mappings
  const list = [];
  for (let i = 1; i <= 8; i += 1) {
    const local = (initial?.[`mapping_${i}_local`] || '').trim();
    const cloud = (initial?.[`mapping_${i}_cloud`] || '').trim();
    if (local || cloud) list.push({ local, cloud });
  }
  if (!list.length && initial?.path_mappings) {
    String(initial.path_mappings).split('\n').forEach((line) => {
      const [local, cloud] = line.split('#').map(s => (s || '').trim());
      if (local && cloud) list.push({ local, cloud });
    });
  }
  if (!list.length) list.push({ local: '', cloud: '' });
  mappings.value = list.slice(0, 8);
}

__mf_45(() => loadFrom(props.initialConfig));
__mf_55(() => props.initialConfig, (v) => loadFrom(v), { deep: true });

function addMapping() {
  if (mappings.value.length < 8) mappings.value.push({ local: '', cloud: '' });
}
function removeMapping(index) {
  mappings.value.splice(index, 1);
}
function resetConfig() {
  Object.assign(config, { ...defaultConfig });
  mappings.value = [{ local: '', cloud: '' }];
}

function saveConfig() {
  saving.value = true;
  error.value = null;
  try {
    const payload = { ...config };
    const clean = mappings.value.filter(m => m.local.trim() && m.cloud.trim());
    for (let i = 1; i <= 8; i += 1) {
      payload[`mapping_${i}_local`] = clean[i - 1]?.local.trim() || '';
      payload[`mapping_${i}_cloud`] = clean[i - 1]?.cloud.trim() || '';
    }
    payload.path_mappings = clean.map(m => `${m.local.trim()}#${m.cloud.trim()}`).join('\n');
    emit('save', payload);
  } catch (e) {
    error.value = String(e);
  } finally {
    saving.value = false;
  }
}

return (_ctx, _cache) => {
  const _component_v_icon = __mf_51("v-icon");
  const _component_v_avatar = __mf_51("v-avatar");
  const _component_v_card_title = __mf_51("v-card-title");
  const _component_v_card_subtitle = __mf_51("v-card-subtitle");
  const _component_v_chip = __mf_51("v-chip");
  const _component_v_card_item = __mf_51("v-card-item");
  const _component_v_card = __mf_51("v-card");
  const _component_v_alert = __mf_51("v-alert");
  const _component_v_tab = __mf_51("v-tab");
  const _component_v_tabs = __mf_51("v-tabs");
  const _component_v_switch = __mf_51("v-switch");
  const _component_v_col = __mf_51("v-col");
  const _component_v_row = __mf_51("v-row");
  const _component_v_text_field = __mf_51("v-text-field");
  const _component_v_card_text = __mf_51("v-card-text");
  const _component_v_window_item = __mf_51("v-window-item");
  const _component_v_combobox = __mf_51("v-combobox");
  const _component_v_btn = __mf_51("v-btn");
  const _component_v_window = __mf_51("v-window");
  const _component_v_spacer = __mf_51("v-spacer");
  const _component_v_card_actions = __mf_51("v-card-actions");

  return (__mf_48(), __mf_30("div", _hoisted_1, [
    __mf_32(_component_v_card, {
      class: "mb-4",
      variant: "tonal",
      color: "primary"
    }, {
      default: __mf_57(() => [
        __mf_32(_component_v_card_item, null, {
          prepend: __mf_57(() => [
            __mf_32(_component_v_avatar, {
              size: "42",
              rounded: ""
            }, {
              default: __mf_57(() => [
                __mf_32(_component_v_icon, {
                  size: "26",
                  color: "primary"
                }, {
                  default: __mf_57(() => [...(_cache[22] || (_cache[22] = [
                    __mf_31("mdi-cloud-sync-outline", -1)
                  ]))]),
                  _: 1
                })
              ]),
              _: 1
            })
          ]),
          append: __mf_57(() => [
            __mf_32(_component_v_chip, {
              color: config.enabled ? 'success' : 'default',
              size: "small",
              variant: "flat"
            }, {
              default: __mf_57(() => [
                __mf_31(__mf_21(config.enabled ? '已启用' : '未启用'), 1)
              ]),
              _: 1
            }, 8, ["color"])
          ]),
          default: __mf_57(() => [
            __mf_32(_component_v_card_title, { class: "text-body-1 font-weight-bold" }, {
              default: __mf_57(() => [...(_cache[23] || (_cache[23] = [
                __mf_31("115 订阅直连", -1)
              ]))]),
              _: 1
            }),
            __mf_32(_component_v_card_subtitle, { class: "text-caption" }, {
              default: __mf_57(() => [...(_cache[24] || (_cache[24] = [
                __mf_31(" 订阅缺集 → 找源 → 转存/离线 → STRM → 刷新媒体库 ", -1)
              ]))]),
              _: 1
            })
          ]),
          _: 1
        })
      ]),
      _: 1
    }),
    (error.value)
      ? (__mf_48(), __mf_28(_component_v_alert, {
          key: 0,
          type: "error",
          variant: "tonal",
          class: "mb-3",
          closable: "",
          "onClick:close": _cache[0] || (_cache[0] = $event => (error.value = null))
        }, {
          default: __mf_57(() => [
            __mf_31(__mf_21(error.value), 1)
          ]),
          _: 1
        }))
      : __mf_29("", true),
    __mf_32(_component_v_tabs, {
      modelValue: tab.value,
      "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((tab).value = $event)),
      color: "primary",
      density: "comfortable",
      "show-arrows": "",
      class: "mb-3"
    }, {
      default: __mf_57(() => [
        (__mf_48(), __mf_30(__mf_23, null, __mf_50(tabs, (item) => {
          return __mf_32(_component_v_tab, {
            key: item.key,
            value: item.key
          }, {
            default: __mf_57(() => [
              __mf_32(_component_v_icon, {
                start: "",
                size: "18"
              }, {
                default: __mf_57(() => [
                  __mf_31(__mf_21(item.icon), 1)
                ]),
                _: 2
              }, 1024),
              __mf_31(__mf_21(item.title), 1)
            ]),
            _: 2
          }, 1032, ["value"])
        }), 64))
      ]),
      _: 1
    }, 8, ["modelValue"]),
    __mf_32(_component_v_window, {
      modelValue: tab.value,
      "onUpdate:modelValue": _cache[20] || (_cache[20] = $event => ((tab).value = $event))
    }, {
      default: __mf_57(() => [
        __mf_32(_component_v_window_item, { value: "basic" }, {
          default: __mf_57(() => [
            __mf_32(_component_v_card, {
              variant: "outlined",
              class: "mb-3"
            }, {
              default: __mf_57(() => [
                __mf_32(_component_v_card_item, null, {
                  default: __mf_57(() => [
                    __mf_32(_component_v_card_title, { class: "text-subtitle-1" }, {
                      default: __mf_57(() => [...(_cache[25] || (_cache[25] = [
                        __mf_31("运行设置", -1)
                      ]))]),
                      _: 1
                    })
                  ]),
                  _: 1
                }),
                __mf_32(_component_v_card_text, null, {
                  default: __mf_57(() => [
                    __mf_32(_component_v_row, { dense: "" }, {
                      default: __mf_57(() => [
                        __mf_32(_component_v_col, {
                          cols: "12",
                          md: "4"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_switch, {
                              modelValue: config.enabled,
                              "onUpdate:modelValue": _cache[2] || (_cache[2] = $event => ((config.enabled) = $event)),
                              label: "启用插件",
                              color: "primary",
                              inset: "",
                              "hide-details": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        }),
                        __mf_32(_component_v_col, {
                          cols: "12",
                          md: "4"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_switch, {
                              modelValue: config.dry_run,
                              "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((config.dry_run) = $event)),
                              label: "试运行",
                              color: "warning",
                              inset: "",
                              "hide-details": "",
                              hint: "只计算不转存",
                              "persistent-hint": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        }),
                        __mf_32(_component_v_col, {
                          cols: "12",
                          md: "4"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_switch, {
                              modelValue: config.notify,
                              "onUpdate:modelValue": _cache[4] || (_cache[4] = $event => ((config.notify) = $event)),
                              label: "同步后通知",
                              color: "primary",
                              inset: "",
                              "hide-details": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        })
                      ]),
                      _: 1
                    }),
                    __mf_32(_component_v_row, {
                      dense: "",
                      class: "mt-2"
                    }, {
                      default: __mf_57(() => [
                        __mf_32(_component_v_col, {
                          cols: "12",
                          md: "6"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_text_field, {
                              modelValue: config.cron,
                              "onUpdate:modelValue": _cache[5] || (_cache[5] = $event => ((config.cron) = $event)),
                              label: "兜底同步周期（Cron）",
                              variant: "outlined",
                              density: "comfortable",
                              hint: "事件触发为主，这里仅兜底，例：0 */2 * * *",
                              "persistent-hint": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        })
                      ]),
                      _: 1
                    })
                  ]),
                  _: 1
                })
              ]),
              _: 1
            })
          ]),
          _: 1
        }),
        __mf_32(_component_v_window_item, { value: "search" }, {
          default: __mf_57(() => [
            __mf_32(_component_v_card, {
              variant: "outlined",
              class: "mb-3"
            }, {
              default: __mf_57(() => [
                __mf_32(_component_v_card_item, null, {
                  default: __mf_57(() => [
                    __mf_32(_component_v_card_title, { class: "text-subtitle-1" }, {
                      default: __mf_57(() => [...(_cache[26] || (_cache[26] = [
                        __mf_31("网盘搜索（pansou）", -1)
                      ]))]),
                      _: 1
                    })
                  ]),
                  _: 1
                }),
                __mf_32(_component_v_card_text, null, {
                  default: __mf_57(() => [
                    __mf_32(_component_v_row, { dense: "" }, {
                      default: __mf_57(() => [
                        __mf_32(_component_v_col, {
                          cols: "12",
                          md: "8"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_text_field, {
                              modelValue: config.pansou_url,
                              "onUpdate:modelValue": _cache[6] || (_cache[6] = $event => ((config.pansou_url) = $event)),
                              label: "搜索地址 *",
                              variant: "outlined",
                              density: "comfortable",
                              placeholder: "http://your-host:port",
                              hint: "pansou 兼容服务地址",
                              "persistent-hint": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        }),
                        __mf_32(_component_v_col, {
                          cols: "6",
                          md: "2"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_text_field, {
                              modelValue: config.pansou_result_limit,
                              "onUpdate:modelValue": _cache[7] || (_cache[7] = $event => ((config.pansou_result_limit) = $event)),
                              modelModifiers: { number: true },
                              label: "结果上限",
                              type: "number",
                              variant: "outlined",
                              density: "comfortable"
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        }),
                        __mf_32(_component_v_col, {
                          cols: "6",
                          md: "2"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_text_field, {
                              modelValue: config.pansou_timeout,
                              "onUpdate:modelValue": _cache[8] || (_cache[8] = $event => ((config.pansou_timeout) = $event)),
                              modelModifiers: { number: true },
                              label: "超时（秒）",
                              type: "number",
                              variant: "outlined",
                              density: "comfortable"
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        })
                      ]),
                      _: 1
                    }),
                    __mf_32(_component_v_row, {
                      dense: "",
                      class: "mt-2"
                    }, {
                      default: __mf_57(() => [
                        __mf_32(_component_v_col, {
                          cols: "12",
                          md: "6"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_combobox, {
                              modelValue: config.pansou_channels,
                              "onUpdate:modelValue": _cache[9] || (_cache[9] = $event => ((config.pansou_channels) = $event)),
                              label: "频道白名单",
                              variant: "outlined",
                              density: "comfortable",
                              chips: "",
                              multiple: "",
                              "closable-chips": "",
                              "hide-details": "",
                              hint: "留空表示不限制频道",
                              "persistent-hint": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        }),
                        __mf_32(_component_v_col, {
                          cols: "12",
                          md: "6"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_combobox, {
                              modelValue: config.quality_prefer,
                              "onUpdate:modelValue": _cache[10] || (_cache[10] = $event => ((config.quality_prefer) = $event)),
                              label: "画质偏好",
                              variant: "outlined",
                              density: "comfortable",
                              chips: "",
                              multiple: "",
                              "closable-chips": "",
                              "hide-details": "",
                              items: ['4K', '1080P', '720P'],
                              hint: "靠前者优先",
                              "persistent-hint": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        })
                      ]),
                      _: 1
                    }),
                    __mf_32(_component_v_row, {
                      dense: "",
                      class: "mt-2"
                    }, {
                      default: __mf_57(() => [
                        __mf_32(_component_v_col, { cols: "12" }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_switch, {
                              modelValue: config.strict_quality,
                              "onUpdate:modelValue": _cache[11] || (_cache[11] = $event => ((config.strict_quality) = $event)),
                              label: "画质不降级",
                              color: "primary",
                              inset: "",
                              "hide-details": "",
                              hint: "已有 4K 时不再用 1080P 补集，避免同一部剧画质混杂",
                              "persistent-hint": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        })
                      ]),
                      _: 1
                    })
                  ]),
                  _: 1
                })
              ]),
              _: 1
            })
          ]),
          _: 1
        }),
        __mf_32(_component_v_window_item, { value: "netdisk" }, {
          default: __mf_57(() => [
            __mf_32(_component_v_card, {
              variant: "outlined",
              class: "mb-3"
            }, {
              default: __mf_57(() => [
                __mf_32(_component_v_card_item, null, {
                  default: __mf_57(() => [
                    __mf_32(_component_v_card_title, { class: "text-subtitle-1" }, {
                      default: __mf_57(() => [...(_cache[27] || (_cache[27] = [
                        __mf_31("115 账号与转存", -1)
                      ]))]),
                      _: 1
                    })
                  ]),
                  _: 1
                }),
                __mf_32(_component_v_card_text, null, {
                  default: __mf_57(() => [
                    __mf_32(_component_v_row, { dense: "" }, {
                      default: __mf_57(() => [
                        __mf_32(_component_v_col, { cols: "12" }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_text_field, {
                              modelValue: config.p115_cookie,
                              "onUpdate:modelValue": _cache[12] || (_cache[12] = $event => ((config.p115_cookie) = $event)),
                              label: "115 Cookie *",
                              variant: "outlined",
                              density: "comfortable",
                              type: showCookie.value ? 'text' : 'password',
                              "append-inner-icon": showCookie.value ? 'mdi-eye-off' : 'mdi-eye',
                              "onClick:appendInner": _cache[13] || (_cache[13] = $event => (showCookie.value = !showCookie.value)),
                              hint: "浏览器登录 115 后从开发者工具复制",
                              "persistent-hint": ""
                            }, null, 8, ["modelValue", "type", "append-inner-icon"])
                          ]),
                          _: 1
                        })
                      ]),
                      _: 1
                    }),
                    __mf_32(_component_v_row, {
                      dense: "",
                      class: "mt-2"
                    }, {
                      default: __mf_57(() => [
                        __mf_32(_component_v_col, {
                          cols: "12",
                          md: "6"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_text_field, {
                              modelValue: config.transfer_root,
                              "onUpdate:modelValue": _cache[14] || (_cache[14] = $event => ((config.transfer_root) = $event)),
                              label: "转存根目录",
                              variant: "outlined",
                              density: "comfortable",
                              placeholder: "/电影/美剧",
                              hint: "115 内路径",
                              "persistent-hint": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        }),
                        __mf_32(_component_v_col, {
                          cols: "6",
                          md: "3"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_text_field, {
                              modelValue: config.max_transfer_per_run,
                              "onUpdate:modelValue": _cache[15] || (_cache[15] = $event => ((config.max_transfer_per_run) = $event)),
                              modelModifiers: { number: true },
                              label: "单轮转存上限",
                              type: "number",
                              variant: "outlined",
                              density: "comfortable"
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        }),
                        __mf_32(_component_v_col, {
                          cols: "6",
                          md: "3"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_switch, {
                              modelValue: config.enable_offline,
                              "onUpdate:modelValue": _cache[16] || (_cache[16] = $event => ((config.enable_offline) = $event)),
                              label: "无源时离线",
                              color: "primary",
                              inset: "",
                              "hide-details": "",
                              hint: "需 115 会员",
                              "persistent-hint": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        })
                      ]),
                      _: 1
                    })
                  ]),
                  _: 1
                })
              ]),
              _: 1
            })
          ]),
          _: 1
        }),
        __mf_32(_component_v_window_item, { value: "strm" }, {
          default: __mf_57(() => [
            __mf_32(_component_v_card, {
              variant: "outlined",
              class: "mb-3"
            }, {
              default: __mf_57(() => [
                __mf_32(_component_v_card_item, null, {
                  default: __mf_57(() => [
                    __mf_32(_component_v_card_title, { class: "text-subtitle-1" }, {
                      default: __mf_57(() => [...(_cache[28] || (_cache[28] = [
                        __mf_31("STRM 与媒体库", -1)
                      ]))]),
                      _: 1
                    })
                  ]),
                  _: 1
                }),
                __mf_32(_component_v_card_text, null, {
                  default: __mf_57(() => [
                    __mf_32(_component_v_row, { dense: "" }, {
                      default: __mf_57(() => [
                        __mf_32(_component_v_col, {
                          cols: "12",
                          md: "4"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_text_field, {
                              modelValue: config.strm_local_root,
                              "onUpdate:modelValue": _cache[17] || (_cache[17] = $event => ((config.strm_local_root) = $event)),
                              label: "STRM 根目录",
                              variant: "outlined",
                              density: "comfortable",
                              placeholder: "/library"
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        }),
                        __mf_32(_component_v_col, {
                          cols: "12",
                          md: "4"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_text_field, {
                              modelValue: config.moviepilot_address,
                              "onUpdate:modelValue": _cache[18] || (_cache[18] = $event => ((config.moviepilot_address) = $event)),
                              label: "MoviePilot 地址 *",
                              variant: "outlined",
                              density: "comfortable",
                              placeholder: "http://your-host:port"
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        }),
                        __mf_32(_component_v_col, {
                          cols: "12",
                          md: "4"
                        }, {
                          default: __mf_57(() => [
                            __mf_32(_component_v_text_field, {
                              modelValue: config.mediaserver_name,
                              "onUpdate:modelValue": _cache[19] || (_cache[19] = $event => ((config.mediaserver_name) = $event)),
                              label: "媒体服务器名称",
                              variant: "outlined",
                              density: "comfortable",
                              hint: "留空则跳过刷新",
                              "persistent-hint": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        })
                      ]),
                      _: 1
                    })
                  ]),
                  _: 1
                })
              ]),
              _: 1
            }),
            __mf_32(_component_v_card, { variant: "outlined" }, {
              default: __mf_57(() => [
                __mf_32(_component_v_card_item, null, {
                  prepend: __mf_57(() => [
                    __mf_32(_component_v_icon, { color: "primary" }, {
                      default: __mf_57(() => [...(_cache[29] || (_cache[29] = [
                        __mf_31("mdi-swap-horizontal", -1)
                      ]))]),
                      _: 1
                    })
                  ]),
                  append: __mf_57(() => [
                    __mf_32(_component_v_btn, {
                      size: "small",
                      variant: "tonal",
                      color: "primary",
                      "prepend-icon": "mdi-plus",
                      disabled: mappings.value.length >= 8,
                      onClick: addMapping
                    }, {
                      default: __mf_57(() => [...(_cache[32] || (_cache[32] = [
                        __mf_31(" 添加 ", -1)
                      ]))]),
                      _: 1
                    }, 8, ["disabled"])
                  ]),
                  default: __mf_57(() => [
                    __mf_32(_component_v_card_title, { class: "text-subtitle-1" }, {
                      default: __mf_57(() => [...(_cache[30] || (_cache[30] = [
                        __mf_31("路径映射", -1)
                      ]))]),
                      _: 1
                    }),
                    __mf_32(_component_v_card_subtitle, { class: "text-caption" }, {
                      default: __mf_57(() => [...(_cache[31] || (_cache[31] = [
                        __mf_31(" 本地目录与 115 目录一一对应，STRM 会写到对应的本地目录 ", -1)
                      ]))]),
                      _: 1
                    })
                  ]),
                  _: 1
                }),
                __mf_32(_component_v_card_text, null, {
                  default: __mf_57(() => [
                    (__mf_48(true), __mf_30(__mf_23, null, __mf_50(mappings.value, (m, i) => {
                      return (__mf_48(), __mf_28(_component_v_row, {
                        key: i,
                        align: "center",
                        class: "mb-1"
                      }, {
                        default: __mf_57(() => [
                          __mf_32(_component_v_col, {
                            cols: "12",
                            sm: "5"
                          }, {
                            default: __mf_57(() => [
                              __mf_32(_component_v_text_field, {
                                modelValue: m.local,
                                "onUpdate:modelValue": $event => ((m.local) = $event),
                                label: `本地目录 ${i + 1}`,
                                variant: "outlined",
                                density: "comfortable",
                                placeholder: "/library/美剧",
                                "hide-details": ""
                              }, null, 8, ["modelValue", "onUpdate:modelValue", "label"])
                            ]),
                            _: 2
                          }, 1024),
                          __mf_32(_component_v_col, {
                            cols: "12",
                            sm: "1",
                            class: "text-center"
                          }, {
                            default: __mf_57(() => [
                              __mf_32(_component_v_icon, { color: "primary" }, {
                                default: __mf_57(() => [...(_cache[33] || (_cache[33] = [
                                  __mf_31("mdi-arrow-left-right-bold", -1)
                                ]))]),
                                _: 1
                              })
                            ]),
                            _: 1
                          }),
                          __mf_32(_component_v_col, {
                            cols: "12",
                            sm: "5"
                          }, {
                            default: __mf_57(() => [
                              __mf_32(_component_v_text_field, {
                                modelValue: m.cloud,
                                "onUpdate:modelValue": $event => ((m.cloud) = $event),
                                label: `115 目录 ${i + 1}`,
                                variant: "outlined",
                                density: "comfortable",
                                placeholder: "/电影/美剧",
                                "hide-details": ""
                              }, null, 8, ["modelValue", "onUpdate:modelValue", "label"])
                            ]),
                            _: 2
                          }, 1024),
                          __mf_32(_component_v_col, {
                            cols: "12",
                            sm: "1",
                            class: "text-right"
                          }, {
                            default: __mf_57(() => [
                              __mf_32(_component_v_btn, {
                                icon: "",
                                variant: "text",
                                color: "error",
                                size: "small",
                                onClick: $event => (removeMapping(i))
                              }, {
                                default: __mf_57(() => [
                                  __mf_32(_component_v_icon, null, {
                                    default: __mf_57(() => [...(_cache[34] || (_cache[34] = [
                                      __mf_31("mdi-delete-outline", -1)
                                    ]))]),
                                    _: 1
                                  })
                                ]),
                                _: 1
                              }, 8, ["onClick"])
                            ]),
                            _: 2
                          }, 1024)
                        ]),
                        _: 2
                      }, 1024))
                    }), 128)),
                    (!mappings.value.length)
                      ? (__mf_48(), __mf_30("div", _hoisted_2, " 还没有映射，点右上角「添加」 "))
                      : __mf_29("", true)
                  ]),
                  _: 1
                })
              ]),
              _: 1
            })
          ]),
          _: 1
        })
      ]),
      _: 1
    }, 8, ["modelValue"]),
    __mf_32(_component_v_card, {
      class: "mt-4",
      variant: "flat"
    }, {
      default: __mf_57(() => [
        __mf_32(_component_v_card_actions, null, {
          default: __mf_57(() => [
            __mf_32(_component_v_btn, {
              variant: "text",
              onClick: resetConfig
            }, {
              default: __mf_57(() => [...(_cache[35] || (_cache[35] = [
                __mf_31("恢复初始值", -1)
              ]))]),
              _: 1
            }),
            __mf_32(_component_v_spacer),
            __mf_32(_component_v_btn, {
              variant: "text",
              onClick: _cache[21] || (_cache[21] = $event => (_ctx.$emit('close')))
            }, {
              default: __mf_57(() => [...(_cache[36] || (_cache[36] = [
                __mf_31("关闭", -1)
              ]))]),
              _: 1
            }),
            __mf_32(_component_v_btn, {
              color: "primary",
              variant: "flat",
              loading: saving.value,
              onClick: saveConfig
            }, {
              default: __mf_57(() => [...(_cache[37] || (_cache[37] = [
                __mf_31("保存", -1)
              ]))]),
              _: 1
            }, 8, ["loading"])
          ]),
          _: 1
        })
      ]),
      _: 1
    })
  ]))
}
}

};
const ConfigComponent = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-eef6aa42"]]);

const Config = /*#__PURE__*/Object.freeze(/*#__PURE__*/Object.defineProperty({
  __proto__: null,
  default: ConfigComponent
}, Symbol.toStringTag, { value: 'Module' }));

export { __mf_21 as $, __mf_45 as A, __mf_44 as B, ConfigComponent as C, __mf_40 as D, __mf_10 as E, __mf_7 as F, __mf_15 as G, __mf_1 as H, __mf_0 as I, __mf_38 as J, __mf_8 as K, __mf_16 as L, __mf_41 as M, __mf_39 as N, __mf_58 as O, __mf_52 as P, __mf_5 as Q, __mf_47 as R, __mf_25 as S, __mf_53 as T, __mf_9 as U, __mf_24 as V, __mf_26 as W, __mf_46 as X, __mf_43 as Y, __mf_6 as Z, __mf_13 as _, __mf_51 as a, __mf_4 as a0, __mf_3 as a1, __mf_2 as a2, Config as a3, __mf_48 as b, __mf_28 as c, __mf_57 as d, __mf_32 as e, __mf_31 as f, __mf_11 as g, __mf_27 as h, __mf_56 as i, __mf_17 as j, __mf_14 as k, __mf_23 as l, __mf_20 as m, __mf_18 as n, __mf_37 as o, __mf_22 as p, __mf_54 as q, __mf_34 as r, __mf_36 as s, __mf_49 as t, __mf_33 as u, __mf_35 as v, __mf_19 as w, __mf_42 as x, __mf_55 as y, __mf_12 as z };
