# FILAMENT_WAIT G-Code command
#
# Copyright (C) 2026  Dmitry Vinogradov <sim.fishing@gmail.com>
#
# This file may be distributed under the terms of the GNU GPLv3 license.

class FilamentWaitCmd:
    def __init__(self,config):
        self.printer = config.get_printer()
        self.timeout = config.getfloat('timeout', default=float('inf'))

        # Register commands
        gcode = self.printer.lookup_object('gcode')
        gcode.register_command("FILAMENT_WAIT", self.cmd_FILAMENT_WAIT, desc=self.cmd_FILAMENT_WAIT_help)


    cmd_FILAMENT_WAIT_help = "Wait for the filament to reach the sensor"
    def cmd_FILAMENT_WAIT(self, gcmd):
        sensor_name = gcmd.get('SENSOR')
        timeout = gcmd.get_float('TIMEOUT', default=self.timeout)

        sensor = self.printer.lookup_object(f"filament_switch_sensor {sensor_name}")

        if not sensor:
            raise gcmd.error(f"Unknown filament_switch_sensor '{sensor_name}'")

        reactor = self.printer.get_reactor()
        eventtime = mark = reactor.monotonic()

        while not self.printer.is_shutdown():
            filament_detected = sensor.get_status(eventtime)['filament_detected']

            if filament_detected:
                return

            if eventtime-mark >= timeout:
                raise gcmd.error("FILAMENT_WAIT timed out")

            eventtime = reactor.pause(eventtime + 1.)  

def load_config(config):
    return FilamentWaitCmd(config)