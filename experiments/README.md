# Experiments

Test-only profiles. None of these is for customers. They exist to find out, on
a real iPhone, whether any profile can deliver the Personal Hotspot APN or the
MMS settings.

## Install links

Open this page in **Safari on the iPhone** and tap a link. Allow the download,
then open Settings, tap **Profile Downloaded** and **Install**.

| ID | Tap to install | What it tries | Expectation |
|----|----------------|---------------|-------------|
| E0 | [internet-apn](https://github.com/GustavHolmstrom-Telavox/mobileapnconf/releases/download/apn-test-1/internet-apn.mobileconfig) | Baseline. Can the MMS and hotspot lines still be typed with a profile installed, and do they stay? | Unknown |
| E1 | [e1-cellular-two-apns](https://github.com/GustavHolmstrom-Telavox/mobileapnconf/releases/download/apn-test-1/e1-cellular-two-apns.mobileconfig) | Current payload, second APN `mms`, guessed `type-mask` / `Type` keys | Same as E0 |
| E2 | [e2-legacy-single-apn](https://github.com/GustavHolmstrom-Telavox/mobileapnconf/releases/download/apn-test-1/e2-legacy-single-apn.mobileconfig) | Deprecated `com.apple.apn.managed` payload, one APN, documented keys only | May be rejected or ignored |
| E4 | [e4-legacy-typed-apns](https://github.com/GustavHolmstrom-Telavox/mobileapnconf/releases/download/apn-test-1/e4-legacy-typed-apns.mobileconfig) | Legacy payload with carrier-bundle style `type-mask`: `internet` for data and hotspot, `mms` for MMS | Long shot for hotspot |
| E3 | [e3-legacy-typed-apns-mms](https://github.com/GustavHolmstrom-Telavox/mobileapnconf/releases/download/apn-test-1/e3-legacy-typed-apns-mms.mobileconfig) | E4 plus an MMSC address | Long shot for MMS |

Run them in the order shown. Skip E4 and E3 if E2 does not install or has no
effect, because they use the same payload.

The links are downloads from the `apn-test-1` pre-release, served as
configuration profiles. After changing a profile, upload it to a new
pre-release and update the links.

The worst outcome of a test profile is that mobile data stops working until
the profile is removed.

## Procedure

Use an iPhone on iOS 27.3 with a Telavox Mobile+ SIM. For each profile:

1. Start clean: no APN profile installed, and the Mobile Data Network screen
   reset (Reset Settings at the bottom of that screen).
2. Install the profile. Note whether it installs, and any error text.
3. Restart the phone.
4. With Wi-Fi off, record:
   - **Screen**: is Mobile Data Network still shown, which lines are filled
     in, and can they be edited?
   - **Data**: does a web page load?
   - **Hotspot**: is Personal Hotspot shown in Settings, can it be turned on,
     and does a connected device get internet?
   - **MMS**: is the MMS Messaging switch shown, and can a picture be sent to
     and received from another number?
   - **Two SIMs**: which SIM did the setting land on?
5. E0 only: type the MMS and Personal Hotspot lines by hand, restart, and
   check that they are still there and working.
6. Remove the profile before the next one
   (Settings > General > VPN & Device Management).

## Results

| ID | iOS | Installs | Data | Hotspot | MMS | Notes |
|----|-----|----------|------|---------|-----|-------|
| E0 |     |          |      |         |     |       |
| E1 |     |          |      |         |     |       |
| E2 |     |          |      |         |     |       |
| E4 |     |          |      |         |     |       |
| E3 |     |          |      |         |     |       |
