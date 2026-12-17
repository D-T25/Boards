# Implement signal health

Derived from renatorgr/Boards d31b532. Use the paired AgOpenWeb Health build.
The upstream v4.5_AiO_WEB.ino.hex in the Git checkout predates this change.
Compile the modified sketch or use the separately labeled implement health HEX.
Target Teensy 4.1, Serial, 450 MHz, Faster, Teensy core 1.58.2.

On the drill board select Implement, save, restart and confirm UDP 9990.
Leave the tractor board in Tractor mode. Its normal messages are unchanged.
The suffix is included in the NMEA checksum. W is the existing work switch.
G is the elapsed milliseconds since the first GGA of the current epoch.
A is the age in milliseconds of the oldest attitude input used.
Ages describe board reception and exclude network latency.

* PAOGI example W1,G10,A20,D1. D1 requires fixed raw dual heading,
  matching epoch, valid roll and fresh inputs. Blended, float, held or
  substitute heading produces D0.
* PANDA example W0,G10,A5,I1. I1 requires usable IMU heading and roll,
  direction lock, no freeze indication and fresh inputs. Check heading
  alignment and tilt sign independently. The flag cannot verify installation.

Bench check with steering outputs disabled. Confirm the board role after reboot.
Verify fixed RTK and attitude, test loss of the secondary antenna or IMU,
and disconnect the implement network for over 1.25 s. Passive should switch
off and stay off on recovery. Verify the tractor still receives its own fixes.
Rearm with the T wheel only when the drill data is healthy. Removing the
offset can cause the tractor to steer toward the original pass.

Run python3 tests/implement_health.py from the repository root for host tests.
