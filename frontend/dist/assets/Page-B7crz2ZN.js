import { a2 as _export_sfc, _ as __mf_13, h as __mf_28, A as __mf_47, a as __mf_53, b as __mf_50, a3 as __mf_31, e as __mf_34, d as __mf_59, f as __mf_33, c as __mf_29, Z as __mf_22, a4 as __mf_30, l as __mf_24, a5 as __mf_52, a6 as __mf_32, a7 as __mf_21 } from './_plugin-vue_export-helper-DXjOwu6T.js';

const _hoisted_1 = { class: "p115-page" };
const _hoisted_2 = { class: "text-caption text-medium-emphasis" };
const _hoisted_3 = { class: "text-caption text-medium-emphasis" };
const _hoisted_4 = {
  key: 0,
  class: "text-caption text-medium-emphasis ml-1"
};
const _hoisted_5 = {
  key: 1,
  class: "text-caption text-medium-emphasis ml-1"
};
const _hoisted_6 = { key: 0 };


const _sfc_main = {
  __name: 'Page',
  props: {
  model: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
},
  emits: ['action'],
  setup(__props, { emit: __emit }) {

const props = __props;
const emit = __emit;

const loading = __mf_13(false);
const syncing = __mf_13(false);
const error = __mf_13(null);
const status = __mf_13({});
const history = __mf_13([]);

const STATE_MAP = {
  ok: { label: '成功', color: 'success' },
  success: { label: '成功', color: 'success' },
  transferred: { label: '已转存', color: 'success' },
  offline_submitted: { label: '已提交离线', color: 'success' },
  skip: { label: '跳过', color: 'warning' },
  no_match: { label: '未找到资源', color: 'info' },
  no_candidate: { label: '无候选', color: 'info' },
  no_transfer: { label: '无需转存', color: 'info' },
  info: { label: '信息', color: 'info' },
  dry_run: { label: '试运行', color: 'secondary' },
  need_vip: { label: '需要会员', color: 'deep-orange' },
  offline_disabled: { label: '未开离线', color: 'secondary' },
  rate_limited: { label: '被限流', color: 'deep-orange' },
  offline_failed: { label: '离线失败', color: 'error' },
  failed: { label: '失败', color: 'error' },
  fail: { label: '失败', color: 'error' },
  error: { label: '失败', color: 'error' },
};

function stateOf(item) {
  return STATE_MAP[String(item?.status || '').toLowerCase()] || { label: item?.status || '未知', color: 'default' }
}

function formatTime(ts) {
  if (!ts) return ''
  const d = new Date(Number(ts) * 1000);
  if (Number.isNaN(d.getTime())) return ''
  const p = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`
}

const store = __mf_28(() => status.value.store || {});
const stats = __mf_28(() => [
  { label: '同步记录', value: store.value.total ?? '-' },
  { label: '今日', value: store.value.today ?? '-' },
  { label: '成功', value: store.value.success ?? '-', color: 'success' },
  { label: '失败', value: store.value.failed ?? '-', color: store.value.failed ? 'error' : '' },
]);

async function load() {
  loading.value = true;
  error.value = null;
  try {
    const [st, hist] = await Promise.all([
      props.api.get('plugin/P115Flow/status').catch(() => null),
      props.api.get('plugin/P115Flow/history').catch(() => null),
    ]);
    if (st) status.value = st.data || st || {};
    if (hist) {
      const data = hist.data || hist;
      history.value = (Array.isArray(data) ? data : (data.items || [])).slice(0, 30);
    }
  } catch (e) {
    error.value = String(e?.message || e);
  } finally {
    loading.value = false;
  }
}

async function runSync() {
  syncing.value = true;
  error.value = null;
  try {
    await props.api.post('plugin/P115Flow/sync', {});
    emit('action', 'sync');
    await load();
  } catch (e) {
    error.value = String(e?.message || e);
  } finally {
    syncing.value = false;
  }
}

__mf_47(load);

return (_ctx, _cache) => {
  const _component_v_icon = __mf_53("v-icon");
  const _component_v_avatar = __mf_53("v-avatar");
  const _component_v_card_title = __mf_53("v-card-title");
  const _component_v_card_subtitle = __mf_53("v-card-subtitle");
  const _component_v_btn = __mf_53("v-btn");
  const _component_v_card_item = __mf_53("v-card-item");
  const _component_v_card = __mf_53("v-card");
  const _component_v_alert = __mf_53("v-alert");
  const _component_v_card_text = __mf_53("v-card-text");
  const _component_v_col = __mf_53("v-col");
  const _component_v_row = __mf_53("v-row");
  const _component_v_chip = __mf_53("v-chip");
  const _component_v_divider = __mf_53("v-divider");
  const _component_v_progress_linear = __mf_53("v-progress-linear");
  const _component_v_list_item_title = __mf_53("v-list-item-title");
  const _component_v_list_item_subtitle = __mf_53("v-list-item-subtitle");
  const _component_v_list_item = __mf_53("v-list-item");
  const _component_v_list = __mf_53("v-list");

  return (__mf_50(), __mf_31("div", _hoisted_1, [
    __mf_34(_component_v_card, {
      variant: "tonal",
      color: "primary",
      class: "mb-3"
    }, {
      default: __mf_59(() => [
        __mf_34(_component_v_card_item, null, {
          prepend: __mf_59(() => [
            __mf_34(_component_v_avatar, {
              size: "40",
              rounded: ""
            }, {
              default: __mf_59(() => [
                __mf_34(_component_v_icon, { size: "24" }, {
                  default: __mf_59(() => [...(_cache[1] || (_cache[1] = [
                    __mf_33("mdi-cloud-sync-outline", -1)
                  ]))]),
                  _: 1
                })
              ]),
              _: 1
            })
          ]),
          append: __mf_59(() => [
            __mf_34(_component_v_btn, {
              size: "small",
              variant: "tonal",
              "prepend-icon": "mdi-refresh",
              loading: loading.value,
              onClick: load
            }, {
              default: __mf_59(() => [...(_cache[4] || (_cache[4] = [
                __mf_33("刷新", -1)
              ]))]),
              _: 1
            }, 8, ["loading"]),
            __mf_34(_component_v_btn, {
              class: "ml-2",
              size: "small",
              color: "primary",
              variant: "flat",
              "prepend-icon": "mdi-sync",
              loading: syncing.value,
              onClick: runSync
            }, {
              default: __mf_59(() => [...(_cache[5] || (_cache[5] = [
                __mf_33("立即同步", -1)
              ]))]),
              _: 1
            }, 8, ["loading"])
          ]),
          default: __mf_59(() => [
            __mf_34(_component_v_card_title, { class: "text-body-1" }, {
              default: __mf_59(() => [...(_cache[2] || (_cache[2] = [
                __mf_33("115 订阅直连", -1)
              ]))]),
              _: 1
            }),
            __mf_34(_component_v_card_subtitle, { class: "text-caption" }, {
              default: __mf_59(() => [...(_cache[3] || (_cache[3] = [
                __mf_33(" 订阅缺集 → 找源 → 转存 → STRM → 刷新媒体库 ", -1)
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
      ? (__mf_50(), __mf_29(_component_v_alert, {
          key: 0,
          type: "error",
          variant: "tonal",
          class: "mb-3",
          closable: "",
          "onClick:close": _cache[0] || (_cache[0] = $event => (error.value = null))
        }, {
          default: __mf_59(() => [
            __mf_33(__mf_22(error.value), 1)
          ]),
          _: 1
        }))
      : __mf_30("", true),
    __mf_34(_component_v_row, {
      dense: "",
      class: "mb-1"
    }, {
      default: __mf_59(() => [
        (__mf_50(true), __mf_31(__mf_24, null, __mf_52(stats.value, (item) => {
          return (__mf_50(), __mf_29(_component_v_col, {
            key: item.label,
            cols: "6",
            md: "3"
          }, {
            default: __mf_59(() => [
              __mf_34(_component_v_card, { variant: "outlined" }, {
                default: __mf_59(() => [
                  __mf_34(_component_v_card_text, { class: "text-center py-3" }, {
                    default: __mf_59(() => [
                      __mf_32("div", {
                        class: __mf_21(["text-h6", item.color ? `text-${item.color}` : ''])
                      }, __mf_22(item.value), 3),
                      __mf_32("div", _hoisted_2, __mf_22(item.label), 1)
                    ]),
                    _: 2
                  }, 1024)
                ]),
                _: 2
              }, 1024)
            ]),
            _: 2
          }, 1024))
        }), 128))
      ]),
      _: 1
    }),
    __mf_34(_component_v_card, {
      variant: "outlined",
      class: "mb-3"
    }, {
      default: __mf_59(() => [
        __mf_34(_component_v_card_text, { class: "py-2 d-flex flex-wrap ga-2 align-center" }, {
          default: __mf_59(() => [
            __mf_34(_component_v_chip, {
              size: "small",
              color: status.value.enabled ? 'success' : 'default',
              variant: "flat"
            }, {
              default: __mf_59(() => [
                __mf_33(__mf_22(status.value.enabled ? '已启用' : '已停用'), 1)
              ]),
              _: 1
            }, 8, ["color"]),
            __mf_34(_component_v_chip, {
              size: "small",
              variant: "tonal",
              "prepend-icon": "mdi-clock-outline"
            }, {
              default: __mf_59(() => [
                __mf_33("兜底 " + __mf_22(status.value.cron || '-'), 1)
              ]),
              _: 1
            }),
            __mf_34(_component_v_chip, {
              size: "small",
              variant: "tonal",
              "prepend-icon": "mdi-folder-cloud-outline"
            }, {
              default: __mf_59(() => [
                __mf_33("转存 " + __mf_22(status.value.transfer_root || '-'), 1)
              ]),
              _: 1
            }),
            __mf_34(_component_v_chip, {
              size: "small",
              variant: "tonal",
              "prepend-icon": "mdi-television-classic"
            }, {
              default: __mf_59(() => [
                __mf_33("媒体库 " + __mf_22(status.value.mediaserver_name || '未设置'), 1)
              ]),
              _: 1
            })
          ]),
          _: 1
        })
      ]),
      _: 1
    }),
    __mf_34(_component_v_card, { variant: "outlined" }, {
      default: __mf_59(() => [
        __mf_34(_component_v_card_item, null, {
          append: __mf_59(() => [
            __mf_32("span", _hoisted_3, "共 " + __mf_22(history.value.length) + " 条", 1)
          ]),
          default: __mf_59(() => [
            __mf_34(_component_v_card_title, { class: "text-subtitle-1" }, {
              default: __mf_59(() => [...(_cache[6] || (_cache[6] = [
                __mf_33("最近同步", -1)
              ]))]),
              _: 1
            })
          ]),
          _: 1
        }),
        __mf_34(_component_v_divider),
        (loading.value)
          ? (__mf_50(), __mf_29(_component_v_progress_linear, {
              key: 0,
              indeterminate: "",
              color: "primary"
            }))
          : __mf_30("", true),
        (history.value.length)
          ? (__mf_50(), __mf_29(_component_v_list, {
              key: 1,
              density: "compact",
              lines: "two"
            }, {
              default: __mf_59(() => [
                (__mf_50(true), __mf_31(__mf_24, null, __mf_52(history.value, (item) => {
                  return (__mf_50(), __mf_29(_component_v_list_item, {
                    key: item.id
                  }, {
                    prepend: __mf_59(() => [
                      __mf_34(_component_v_chip, {
                        color: stateOf(item).color,
                        size: "small",
                        variant: "flat",
                        class: "mr-3 p115-chip"
                      }, {
                        default: __mf_59(() => [
                          __mf_33(__mf_22(stateOf(item).label), 1)
                        ]),
                        _: 2
                      }, 1032, ["color"])
                    ]),
                    default: __mf_59(() => [
                      __mf_34(_component_v_list_item_title, { class: "text-body-2" }, {
                        default: __mf_59(() => [
                          __mf_33(__mf_22(item.title || '未命名') + " ", 1),
                          (item.season)
                            ? (__mf_50(), __mf_31("span", _hoisted_4, "第 " + __mf_22(item.season) + " 季", 1))
                            : __mf_30("", true),
                          (item.episodes)
                            ? (__mf_50(), __mf_31("span", _hoisted_5, "第 " + __mf_22(item.episodes) + " 集", 1))
                            : __mf_30("", true)
                        ]),
                        _: 2
                      }, 1024),
                      __mf_34(_component_v_list_item_subtitle, { class: "text-caption" }, {
                        default: __mf_59(() => [
                          __mf_33(__mf_22(formatTime(item.ts)), 1),
                          (item.message)
                            ? (__mf_50(), __mf_31("span", _hoisted_6, " · " + __mf_22(item.message), 1))
                            : __mf_30("", true)
                        ]),
                        _: 2
                      }, 1024)
                    ]),
                    _: 2
                  }, 1024))
                }), 128))
              ]),
              _: 1
            }))
          : (!loading.value)
            ? (__mf_50(), __mf_29(_component_v_card_text, {
                key: 2,
                class: "text-caption text-medium-emphasis"
              }, {
                default: __mf_59(() => [...(_cache[7] || (_cache[7] = [
                  __mf_33("还没有同步记录", -1)
                ]))]),
                _: 1
              }))
            : __mf_30("", true)
      ]),
      _: 1
    })
  ]))
}
}

};
const Page = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-5c8f35db"]]);

export { Page as default };
