# 取证清单 · EVIDENCE

> 生成时间：2026-11-30T02:10:40；条目数：47；来源：`audit/forensic/manifest.json`。
> 哈希由 `scripts/audit_forensic.py --build` 从磁盘实测；`--verify` 可一键重建并校验。

| 类型 | id | 声明 | 路径 | 字节 | SHA256(前16) | 状态 |
|---|---|---|---|---:|---|---|
| code_path | C-catalog | Module catalog is the business-source of truth | `src/protolink/catalog.py` | 8377 | `66e6e77973b3e557…` | PRESENT |
| code_path | C-theme | Two-theme QSS generated from single source | `src/protolink/ui/theme_qt.py` | 44919 | `dc07ea46d621cfe7…` | PRESENT |
| code_path | C-p7prims | P7 shared page primitives used by all pages | `src/protolink/ui/widgets/p7_primitives.py` | 29372 | `1abdf747e0395ed8…` | PRESENT |
| cross | X-matrix | 15 pages x dark/light x 1440/1280 render + overflow + keyboard reachability | `audit/matrix/matrix-results.json` | 22842 | `0d59c10cec583337…` | PRESENT |
| doc | D-status | Single-source status (version/progress/baseline) | `docs/STATUS.md` | 3575 | `516c6953f232323a…` | PRESENT |
| doc | D-blueprint | Blueprint, gates, tech debt | `docs/BLUEPRINT.md` | 4883 | `4694e05584fe44e1…` | PRESENT |
| doc | D-ledger | Module ledger & evidence index | `docs/seal/LEDGER.md` | 5171 | `3113aa8e5981bd8a…` | PRESENT |
| integration | T-serial-loopback | Serial loop:// open/send/receive/close + service lifecycle | `tests/test_serial_transport.py` | 2980 | `c92a27e56037d925…` | PRESENT |
| integration | T-serial-loopback | Serial loop:// open/send/receive/close + service lifecycle | `tests/test_serial_service.py` | 7696 | `9a568a8ec942ba8b…` | PRESENT |
| integration | T-modbus-rtu-accept | Modbus RTU end-to-end acceptance path (build request -> parse) | `tests/test_modbus_rtu_workflow_acceptance.py` | 3539 | `9645a60ab23e5beb…` | PRESENT |
| integration | T-modbus-rtu-accept | Modbus RTU end-to-end acceptance path (build request -> parse) | `src/protolink/core/modbus_rtu_parser.py` | 4299 | `3708b333b2374089…` | PRESENT |
| integration | T-modbus-tcp-accept | Modbus TCP end-to-end acceptance path (MBAP/PDU) | `tests/test_modbus_tcp_workflow_acceptance.py` | 4045 | `92a9191601cb2f86…` | PRESENT |
| integration | T-modbus-tcp-accept | Modbus TCP end-to-end acceptance path (MBAP/PDU) | `src/protolink/core/modbus_tcp_parser.py` | 5188 | `0df800539e84e38c…` | PRESENT |
| integration | T-tcp-loopback | TCP client/server loopback transport | `tests/test_tcp_client_transport.py` | 2395 | `b248a130d0ec5836…` | PRESENT |
| integration | T-tcp-loopback | TCP client/server loopback transport | `tests/test_tcp_server_transport.py` | 3574 | `6229f51f7d20835a…` | PRESENT |
| integration | T-udp | UDP open/send/receive/close transport | `tests/test_udp_transport.py` | 2461 | `c65b1d0e70f956f6…` | PRESENT |
| integration | T-udp | UDP open/send/receive/close transport | `tests/test_udp_service.py` | 3443 | `4465cee420790e1a…` | PRESENT |
| integration | T-mqtt | MQTT client & server transports (local broker) | `tests/test_mqtt_client_transport.py` | 2769 | `b0a21ec2022b3220…` | PRESENT |
| integration | T-mqtt | MQTT client & server transports (local broker) | `tests/test_mqtt_server_transport.py` | 2966 | `ff8ae5580a833c06…` | PRESENT |
| integration | T-automation-script | Rule engine service + script console execution & errors | `tests/test_rule_engine_service.py` | 8097 | `4964da4bbc628d80…` | PRESENT |
| integration | T-automation-script | Rule engine service + script console execution & errors | `tests/test_script_console_service.py` | 1993 | `a8b938305a66bd1f…` | PRESENT |
| integration | T-automation-script | Rule engine service + script console execution & errors | `tests/test_auto_response_runtime_service.py` | 6032 | `0ef6c5eaa6ad6a7d…` | PRESENT |
| integration | T-network-tools | Network diagnostics read-only probe + failure handling | `tests/test_network_tools_service.py` | 1678 | `f86249dda0c951db…` | PRESENT |
| integration | T-network-tools | Network diagnostics read-only probe + failure handling | `src/protolink/core/device_scan.py` | 6472 | `28dfc4fc3cbcf48c…` | PRESENT |
| integration | T-register-monitor | Register monitor upsert/decode + live modbus binding | `tests/test_register_monitor_service.py` | 4554 | `153bd12feb8c2729…` | PRESENT |
| integration | T-register-monitor | Register monitor upsert/decode + live modbus binding | `src/protolink/core/register_monitor.py` | 2849 | `f5bf02e23c270788…` | PRESENT |
| integration | T-packet-replay | Packet replay plan execute / target switch guards | `tests/test_packet_replay_service.py` | 7650 | `cce7b2cc95a21147…` | PRESENT |
| integration | T-packet-replay | Packet replay plan execute / target switch guards | `tests/test_packet_replay.py` | 3629 | `93543109ca21bd6a…` | PRESENT |
| integration | T-config-persist | Settings/workspace atomic persistence & recovery | `tests/test_settings.py` | 5412 | `93d7d91a4ebc4357…` | PRESENT |
| integration | T-config-persist | Settings/workspace atomic persistence & recovery | `tests/test_workspace.py` | 3176 | `b497fb157dd98bf9…` | PRESENT |
| integration | T-config-persist | Settings/workspace atomic persistence & recovery | `tests/test_documents.py` | 1572 | `afe0f834dc858b20…` | PRESENT |
| integration | T-frame-buffer | Frame buffer retention caps & eviction | `tests/test_frame_buffer.py` | 2474 | `da6854ed6641499d…` | PRESENT |
| integration | T-frame-buffer | Frame buffer retention caps & eviction | `src/protolink/core/frame_buffer.py` | 4830 | `98ee41b88b5868f9…` | PRESENT |
| integration | T-ui-pages | All page panels constructible and interactive (offscreen QTest) | `tests/test_ui_main_window.py` | 18486 | `e713fb965ca71bf3…` | PRESENT |
| integration | T-ui-pages | All page panels constructible and interactive (offscreen QTest) | `tests/test_ui_page_primitives.py` | 2987 | `9c4d86f66f161957…` | PRESENT |
| integration | T-ui-pages | All page panels constructible and interactive (offscreen QTest) | `tests/test_ui_owner_surface_consistency.py` | 6639 | `285b43a69765abd4…` | PRESENT |
| screenshot | S-p7-prod | P7 14-page production screenshots (Qt offscreen, real MainWindow) | `design/a-ultimate-v9/p7-production-shots/manifest.json` | 18542 | `adcf74fb5fa15732…` | PRESENT |
| screenshot | S-serial-prod | Serial v9 production screenshots (Qt offscreen) | `design/a-ultimate-v9/production-shots/manifest.json` | 3095 | `271a563debfadc89…` | PRESENT |
| screenshot | S-states | P7 five-state component screenshots (empty/waiting/processing/fault x theme) | `design/a-ultimate-v9/p7-production-shots/states/manifest.json` | 3726 | `6ecfbdb5117dcdff…` | PRESENT |
| unit | T-data-tools | Data tools encode/checksum modes and error surfacing | `tests/test_data_tools_service.py` | 945 | `3db79333e1b85906…` | PRESENT |
| unit | T-data-tools | Data tools encode/checksum modes and error surfacing | `src/protolink/core/data_tools.py` | 715 | `289aee8aebfb17de…` | PRESENT |
| unit | T-temp-handoff | Temp handoff credential redaction | `tests/test_temp_handoff.py` | 2418 | `8a74c3d8711ee8a5…` | PRESENT |
| unit | T-temp-handoff | Temp handoff credential redaction | `src/protolink/core/temp_handoff.py` | 4114 | `9153f66ae4e12911…` | PRESENT |
| unit | T-packaging | Packaging & installer CLI surface | `tests/test_packaging.py` | 61100 | `6ca78141f58c2ea9…` | PRESENT |
| unit | T-packaging | Packaging & installer CLI surface | `src/protolink/core/packaging.py` | 100941 | `477d3e21320d682a…` | PRESENT |
| unit | T-catalog | 15-module catalog integrity | `tests/test_catalog.py` | 1059 | `c1d78d092754edda…` | PRESENT |
| unit | T-catalog | 15-module catalog integrity | `src/protolink/catalog.py` | 8377 | `66e6e77973b3e557…` | PRESENT |
