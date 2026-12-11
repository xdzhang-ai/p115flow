import { a2 as _export_sfc, _ as __mf_13, A as __mf_47, a as __mf_53, b as __mf_50, a3 as __mf_31, e as __mf_34, d as __mf_59, f as __mf_33, c as __mf_29, Z as __mf_22, a4 as __mf_30, a6 as __mf_32, l as __mf_24, a5 as __mf_52, a7 as __mf_21 } from './_plugin-vue_export-helper-DXjOwu6T.js';

const _hoisted_1 = { class: "p115-page" };
const _hoisted_2 = { class: "d-flex align-center mb-2" };
const _hoisted_3 = {
  key: 0,
  class: "text-caption text-medium-emphasis"
};
const _hoisted_4 = { key: 0 };
const _hoisted_5 = { class: "p115-steps" };
const _hoisted_6 = { class: "p115-node" };
const _hoisted_7 = { class: "p115-dot" };
const _hoisted_8 = { class: "p115-label" };
const _hoisted_9 = { class: "text-caption text-medium-emphasis" };
const _hoisted_10 = {
  key: 0,
  class: "text-caption text-medium-emphasis ml-1"
};
const _hoisted_11 = { key: 0 };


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
const pipelines = __mf_13([]);
const history = __mf_13([]);

const STATE_MAP = {
  ok: { label: '成功', color: 'success' },
  success: { label: '成功', color: 'success' },
  transferred: { label: '已转存', color: 'success' },
  offline_submitted: { label: '已提交离线', color: 'success' },
  skip: { label: '已完成', color: 'success' },
  info: { label: '信息', color: 'info' },
  no_match: { label: '未找到资源', color: 'info' },
  no_candidate: { label: '无候选', color: 'info' },
  no_transfer: { label: '无需转存', color: 'info' },
  pending: { label: '等待触发', color: 'default' },
  dry_run: { label: '试运行', color: 'secondary' },
  need_vip: { label: '需要会员', color: 'deep-orange' },
  offline_disabled: { label: '未开离线', color: 'secondary' },
  rate_limited: { label: '被限流', color: 'deep-orange' },
  offline_failed: { label: '离线失败', color: 'error' },
  failed: { label: '失败', color: 'error' },
  fail: { label: '失败', color: 'error' },
  error: { label: '失败', color: 'error' },
};

function stateOf(status) {
  return STATE_MAP[String(status || '').toLowerCase()] || { label: status || '未知', color: 'default' }
}
function stateLabel(status) { return stateOf(status).label }
function chipColor(status) { return stateOf(status).color }

function episodeText(item) {
  if (item.total_episode == null) return ''
  const lack = Number(item.lack_episode || 0);
  const total = Number(item.total_episode || 0);
  return `${total - lack}/${total} 集`
}

function formatTime(ts) {
  if (!ts) return ''
  const d = new Date(Number(ts) * 1000);
  if (Number.isNaN(d.getTime())) return ''
  const p = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`
}

async function load() {
  loading.value = true;
  error.value = null;
  try {
    const [flow, hist] = await Promise.all([
      props.api.get('plugin/P115Flow/pipeline').catch(() => null),
      props.api.get('plugin/P115Flow/history').catch(() => null),
    ]);
    if (flow) pipelines.value = (flow.data || flow || []).slice(0, 20);
    if (hist) {
      const data = hist.data || hist;
      history.value = (Array.isArray(data) ? data : (data.items || [])).slice(0, 15);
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
  const _component_v_chip = __mf_53("v-chip");
  const _component_v_progress_linear = __mf_53("v-progress-linear");
  const _component_v_card_text = __mf_53("v-card-text");
  const _component_v_divider = __mf_53("v-divider");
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
                __mf_33("订阅 → 搜索 → 转存 → STRM → 媒体库", -1)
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
    __mf_32("div", _hoisted_2, [
      _cache[6] || (_cache[6] = __mf_32("span", { class: "text-subtitle-1 font-weight-medium" }, "任务流", -1)),
      __mf_34(_component_v_chip, {
        size: "x-small",
        variant: "tonal",
        class: "ml-2"
      }, {
        default: __mf_59(() => [
          __mf_33(__mf_22(pipelines.value.length) + " 个订阅", 1)
        ]),
        _: 1
      })
    ]),
    (loading.value)
      ? (__mf_50(), __mf_29(_component_v_progress_linear, {
          key: 1,
          indeterminate: "",
          color: "primary",
          class: "mb-2"
        }))
      : __mf_30("", true),
    (__mf_50(true), __mf_31(__mf_24, null, __mf_52(pipelines.value, (item) => {
      return (__mf_50(), __mf_29(_component_v_card, {
        key: item.subscribe_id,
        variant: "outlined",
        class: "mb-3 p115-flow"
      }, {
        default: __mf_59(() => [
          __mf_34(_component_v_card_item, { class: "py-2" }, {
            default: __mf_59(() => [
              __mf_34(_component_v_card_title, { class: "text-body-2 d-flex align-center flex-wrap ga-2" }, {
                default: __mf_59(() => [
                  __mf_33(__mf_22(item.title) + " ", 1),
                  (item.season)
                    ? (__mf_50(), __mf_31("span", _hoisted_3, "第 " + __mf_22(item.season) + " 季", 1))
                    : __mf_30("", true),
                  __mf_34(_component_v_chip, {
                    color: chipColor(item.status),
                    size: "x-small",
                    variant: "flat"
                  }, {
                    default: __mf_59(() => [
                      __mf_33(__mf_22(stateLabel(item.status)), 1)
                    ]),
                    _: 2
                  }, 1032, ["color"]),
                  (episodeText(item))
                    ? (__mf_50(), __mf_29(_component_v_chip, {
                        key: 1,
                        size: "x-small",
                        variant: "tonal"
                      }, {
                        default: __mf_59(() => [
                          __mf_33(__mf_22(episodeText(item)), 1)
                        ]),
                        _: 2
                      }, 1024))
                    : __mf_30("", true)
                ]),
                _: 2
              }, 1024),
              __mf_34(_component_v_card_subtitle, { class: "text-caption" }, {
                default: __mf_59(() => [
                  __mf_33(__mf_22(formatTime(item.time)), 1),
                  (item.message)
                    ? (__mf_50(), __mf_31("span", _hoisted_4, " · " + __mf_22(item.message), 1))
                    : __mf_30("", true)
                ]),
                _: 2
              }, 1024)
            ]),
            _: 2
          }, 1024),
          __mf_34(_component_v_card_text, { class: "pt-0 pb-2" }, {
            default: __mf_59(() => [
              __mf_32("div", _hoisted_5, [
                (__mf_50(true), __mf_31(__mf_24, null, __mf_52(item.steps, (step, i) => {
                  return (__mf_50(), __mf_31("div", {
                    key: step.key,
                    class: __mf_21(["p115-step", `is-${step.state}`])
                  }, [
                    (i > 0)
                      ? (__mf_50(), __mf_31("div", {
                          key: 0,
                          class: __mf_21(["p115-line", i <= item.node ? 'is-done' : ''])
                        }, null, 2))
                      : __mf_30("", true),
                    __mf_32("div", _hoisted_6, [
                      __mf_32("div", _hoisted_7, [
                        (step.state === 'done')
                          ? (__mf_50(), __mf_29(_component_v_icon, {
                              key: 0,
                              size: "12"
                            }, {
                              default: __mf_59(() => [...(_cache[7] || (_cache[7] = [
                                __mf_33("mdi-check", -1)
                              ]))]),
                              _: 1
                            }))
                          : (step.state === 'current')
                            ? (__mf_50(), __mf_29(_component_v_icon, {
                                key: 1,
                                size: "12"
                              }, {
                                default: __mf_59(() => [...(_cache[8] || (_cache[8] = [
                                  __mf_33("mdi-circle", -1)
                                ]))]),
                                _: 1
                              }))
                            : __mf_30("", true)
                      ]),
                      __mf_32("div", _hoisted_8, __mf_22(step.label), 1)
                    ])
                  ], 2))
                }), 128))
              ])
            ]),
            _: 2
          }, 1024)
        ]),
        _: 2
      }, 1024))
    }), 128)),
    (!pipelines.value.length && !loading.value)
      ? (__mf_50(), __mf_29(_component_v_card, {
          key: 2,
          variant: "outlined"
        }, {
          default: __mf_59(() => [
            __mf_34(_component_v_card_text, { class: "text-caption text-medium-emphasis" }, {
              default: __mf_59(() => [...(_cache[9] || (_cache[9] = [
                __mf_33("当前没有运行中的订阅", -1)
              ]))]),
              _: 1
            })
          ]),
          _: 1
        }))
      : __mf_30("", true),
    __mf_34(_component_v_card, {
      variant: "outlined",
      class: "mt-4"
    }, {
      default: __mf_59(() => [
        __mf_34(_component_v_card_item, null, {
          append: __mf_59(() => [
            __mf_32("span", _hoisted_9, "共 " + __mf_22(history.value.length) + " 条", 1)
          ]),
          default: __mf_59(() => [
            __mf_34(_component_v_card_title, { class: "text-subtitle-1" }, {
              default: __mf_59(() => [...(_cache[10] || (_cache[10] = [
                __mf_33("最近活动", -1)
              ]))]),
              _: 1
            })
          ]),
          _: 1
        }),
        __mf_34(_component_v_divider),
        (history.value.length)
          ? (__mf_50(), __mf_29(_component_v_list, {
              key: 0,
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
                        color: chipColor(item.status),
                        size: "small",
                        variant: "flat",
                        class: "mr-3 p115-chip"
                      }, {
                        default: __mf_59(() => [
                          __mf_33(__mf_22(stateLabel(item.status)), 1)
                        ]),
                        _: 2
                      }, 1032, ["color"])
                    ]),
                    default: __mf_59(() => [
                      __mf_34(_component_v_list_item_title, { class: "text-body-2" }, {
                        default: __mf_59(() => [
                          __mf_33(__mf_22(item.title || '未命名') + " ", 1),
                          (item.season)
                            ? (__mf_50(), __mf_31("span", _hoisted_10, "第 " + __mf_22(item.season) + " 季", 1))
                            : __mf_30("", true)
                        ]),
                        _: 2
                      }, 1024),
                      __mf_34(_component_v_list_item_subtitle, { class: "text-caption" }, {
                        default: __mf_59(() => [
                          __mf_33(__mf_22(formatTime(item.ts)), 1),
                          (item.message)
                            ? (__mf_50(), __mf_31("span", _hoisted_11, " · " + __mf_22(item.message), 1))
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
          : (__mf_50(), __mf_29(_component_v_card_text, {
              key: 1,
              class: "text-caption text-medium-emphasis"
            }, {
              default: __mf_59(() => [...(_cache[11] || (_cache[11] = [
                __mf_33("还没有记录", -1)
              ]))]),
              _: 1
            }))
      ]),
      _: 1
    })
  ]))
}
}

};
const Page = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-3abe4c6f"]]);

export { Page as default };
