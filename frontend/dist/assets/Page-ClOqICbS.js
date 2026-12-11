import { a2 as _export_sfc, _ as __mf_13, h as __mf_27, A as __mf_46, a as __mf_52, b as __mf_49, a3 as __mf_30, e as __mf_33, d as __mf_58, f as __mf_32, c as __mf_28, Z as __mf_21, a4 as __mf_29, l as __mf_23, a5 as __mf_51, a6 as __mf_31 } from './_plugin-vue_export-helper-B20out9V.js';

const _hoisted_1 = { class: "p115-page" };
const _hoisted_2 = { class: "text-h6" };
const _hoisted_3 = { class: "text-caption text-medium-emphasis" };
const _hoisted_4 = {
  key: 1,
  class: "text-caption text-medium-emphasis"
};
const _hoisted_5 = { class: "d-flex align-center flex-wrap" };
const _hoisted_6 = { class: "text-body-2" };
const _hoisted_7 = {
  key: 0,
  class: "text-caption text-medium-emphasis ml-2"
};
const _hoisted_8 = { class: "text-caption text-medium-emphasis" };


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

const stats = __mf_27(() => [
  { label: '状态', value: status.value.enabled === false ? '已停用' : '运行中' },
  { label: '已转存文件', value: status.value.total_files ?? '-' },
  { label: '解析到 STRM', value: status.value.total_strm ?? '-' },
  { label: '同步记录', value: history.value.length },
]);

function dotColor(item) {
  const s = String(item.status || '');
  if (s.includes('ok') || s.includes('success')) return 'success'
  if (s.includes('fail') || s.includes('error')) return 'error'
  if (s.includes('skip')) return 'warning'
  return 'info'
}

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
      history.value = Array.isArray(data) ? data : (data.items || []);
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

__mf_46(load);

return (_ctx, _cache) => {
  const _component_v_icon = __mf_52("v-icon");
  const _component_v_avatar = __mf_52("v-avatar");
  const _component_v_card_title = __mf_52("v-card-title");
  const _component_v_card_subtitle = __mf_52("v-card-subtitle");
  const _component_v_btn = __mf_52("v-btn");
  const _component_v_card_item = __mf_52("v-card-item");
  const _component_v_card = __mf_52("v-card");
  const _component_v_alert = __mf_52("v-alert");
  const _component_v_card_text = __mf_52("v-card-text");
  const _component_v_col = __mf_52("v-col");
  const _component_v_row = __mf_52("v-row");
  const _component_v_progress_linear = __mf_52("v-progress-linear");
  const _component_v_chip = __mf_52("v-chip");
  const _component_v_timeline_item = __mf_52("v-timeline-item");
  const _component_v_timeline = __mf_52("v-timeline");

  return (__mf_49(), __mf_30("div", _hoisted_1, [
    __mf_33(_component_v_card, {
      variant: "tonal",
      color: "primary",
      class: "mb-3"
    }, {
      default: __mf_58(() => [
        __mf_33(_component_v_card_item, null, {
          prepend: __mf_58(() => [
            __mf_33(_component_v_avatar, {
              size: "40",
              rounded: ""
            }, {
              default: __mf_58(() => [
                __mf_33(_component_v_icon, { size: "24" }, {
                  default: __mf_58(() => [...(_cache[1] || (_cache[1] = [
                    __mf_32("mdi-cloud-sync-outline", -1)
                  ]))]),
                  _: 1
                })
              ]),
              _: 1
            })
          ]),
          append: __mf_58(() => [
            __mf_33(_component_v_btn, {
              size: "small",
              variant: "tonal",
              "prepend-icon": "mdi-refresh",
              loading: loading.value,
              onClick: load
            }, {
              default: __mf_58(() => [...(_cache[4] || (_cache[4] = [
                __mf_32(" 刷新 ", -1)
              ]))]),
              _: 1
            }, 8, ["loading"]),
            __mf_33(_component_v_btn, {
              class: "ml-2",
              size: "small",
              color: "primary",
              variant: "flat",
              "prepend-icon": "mdi-sync",
              loading: syncing.value,
              onClick: runSync
            }, {
              default: __mf_58(() => [...(_cache[5] || (_cache[5] = [
                __mf_32(" 立即同步 ", -1)
              ]))]),
              _: 1
            }, 8, ["loading"])
          ]),
          default: __mf_58(() => [
            __mf_33(_component_v_card_title, { class: "text-body-1" }, {
              default: __mf_58(() => [...(_cache[2] || (_cache[2] = [
                __mf_32("115 订阅直连", -1)
              ]))]),
              _: 1
            }),
            __mf_33(_component_v_card_subtitle, { class: "text-caption" }, {
              default: __mf_58(() => [...(_cache[3] || (_cache[3] = [
                __mf_32(" 订阅缺集 → 找源 → 转存 → STRM → 刷新媒体库 ", -1)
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
      ? (__mf_49(), __mf_28(_component_v_alert, {
          key: 0,
          type: "error",
          variant: "tonal",
          class: "mb-3",
          closable: "",
          "onClick:close": _cache[0] || (_cache[0] = $event => (error.value = null))
        }, {
          default: __mf_58(() => [
            __mf_32(__mf_21(error.value), 1)
          ]),
          _: 1
        }))
      : __mf_29("", true),
    __mf_33(_component_v_row, {
      dense: "",
      class: "mb-2"
    }, {
      default: __mf_58(() => [
        (__mf_49(true), __mf_30(__mf_23, null, __mf_51(stats.value, (item) => {
          return (__mf_49(), __mf_28(_component_v_col, {
            key: item.label,
            cols: "6",
            md: "3"
          }, {
            default: __mf_58(() => [
              __mf_33(_component_v_card, { variant: "outlined" }, {
                default: __mf_58(() => [
                  __mf_33(_component_v_card_text, { class: "text-center py-3" }, {
                    default: __mf_58(() => [
                      __mf_31("div", _hoisted_2, __mf_21(item.value), 1),
                      __mf_31("div", _hoisted_3, __mf_21(item.label), 1)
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
    __mf_33(_component_v_card, { variant: "outlined" }, {
      default: __mf_58(() => [
        __mf_33(_component_v_card_item, null, {
          default: __mf_58(() => [
            __mf_33(_component_v_card_title, { class: "text-subtitle-1" }, {
              default: __mf_58(() => [...(_cache[6] || (_cache[6] = [
                __mf_32("最近同步", -1)
              ]))]),
              _: 1
            })
          ]),
          _: 1
        }),
        __mf_33(_component_v_card_text, null, {
          default: __mf_58(() => [
            (loading.value)
              ? (__mf_49(), __mf_28(_component_v_progress_linear, {
                  key: 0,
                  indeterminate: "",
                  color: "primary",
                  class: "mb-2"
                }))
              : __mf_29("", true),
            (!history.value.length && !loading.value)
              ? (__mf_49(), __mf_30("div", _hoisted_4, " 还没有记录 "))
              : (__mf_49(), __mf_28(_component_v_timeline, {
                  key: 2,
                  density: "compact",
                  side: "end"
                }, {
                  default: __mf_58(() => [
                    (__mf_49(true), __mf_30(__mf_23, null, __mf_51(history.value, (item, i) => {
                      return (__mf_49(), __mf_28(_component_v_timeline_item, {
                        key: i,
                        "dot-color": dotColor(item),
                        size: "small"
                      }, {
                        default: __mf_58(() => [
                          __mf_31("div", _hoisted_5, [
                            __mf_33(_component_v_chip, {
                              size: "x-small",
                              color: dotColor(item),
                              variant: "flat",
                              class: "mr-2"
                            }, {
                              default: __mf_58(() => [
                                __mf_32(__mf_21(item.status), 1)
                              ]),
                              _: 2
                            }, 1032, ["color"]),
                            __mf_31("span", _hoisted_6, __mf_21(item.title || item.media_type || '-'), 1),
                            (item.detail)
                              ? (__mf_49(), __mf_30("span", _hoisted_7, __mf_21(item.detail), 1))
                              : __mf_29("", true)
                          ]),
                          __mf_31("div", _hoisted_8, __mf_21(item.created_at || item.time || ''), 1)
                        ]),
                        _: 2
                      }, 1032, ["dot-color"]))
                    }), 128))
                  ]),
                  _: 1
                }))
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
const Page = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-6c31cba7"]]);

export { Page as default };
