# Automation planner: scope and design rules

## User choice

Automation is optional and selected independently for each project:

- Recommend a platform;
- Loxone;
- Siemens LOGO! / S7 or other Siemens PLC;
- Home Assistant;
- generic PLC / industrial EMS;
- custom integration;
- no central automation.

The selected platform must not change the physical energy-system sizing unless a real interface or control constraint makes a device incompatible.

## Planned outputs

- architecture diagram and responsibility boundaries;
- device and protocol compatibility matrix;
- Modbus TCP/RTU register map references where officially available;
- MQTT topic/interface proposal;
- digital and analog I/O list;
- control points, units, read/write direction and update rate;
- operating modes: self-consumption, low tariff, backup reserve, comfort, safe fallback;
- alarms, interlocks and loss-of-communications behavior.

## Platform notes

### Loxone
Potentially suitable for residential building automation and supervisory energy management. Confirm exact Miniserver extensions, supported device integrations, Modbus capability and licensing for the selected installation.

### Siemens LOGO! / S7
LOGO! is suitable for compact sequential logic, pump/valve control and simple interlocks. More complex multi-energy optimization, data handling and extensive communications may require an S7 PLC or separate EMS. Confirm exact LOGO! generation and communication module before generating a design.

### Home Assistant
Useful as an integration, visualization and orchestration layer. Do not treat it as a substitute for certified protective controls or a deterministic safety PLC.

### Generic PLC / EMS
Use protocol-neutral point lists and explicit ownership of each control loop. Avoid two controllers writing the same setpoint without arbitration.

## Safety boundary

Grid protection, anti-islanding, battery BMS protections, thermal cut-outs, pressure/flow protection, burner safety and emergency stops must remain local, certified and independent of cloud services or the optimizer. The planner provides engineering documentation, not deployable safety code.
