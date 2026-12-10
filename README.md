# mobileapnconf

iOS configuration profiles that set the mobile-data APN on an iPhone with a
Telavox SIM, so users do not have to type it in after iOS 27.3.

## What the profile sets, and what it cannot

| Line on the Mobile Data Network screen | Value              | Set by the profile |
|----------------------------------------|--------------------|--------------------|
| Mobile Data: APN                       | `internet`         | Yes                |
| MMS: APN                               | `mms`              | No                 |
| MMS: MMSC                              | `http://mms.media` | No                 |
| Personal Hotspot: APN                  | `internet`         | No                 |

The `com.apple.cellular` payload documents an APN name, authentication,
username and password, proxy, and IP-version settings. It has no APN type and
no field for an MMSC address, and Apple has stated that the Personal Hotspot
APN cannot be set by a configuration profile. On an iPhone those settings come
from Apple's carrier bundle or from manual entry.

What the profile does add over typing: Apple says manually entered APN
settings are reset by an iOS update unless a configuration profile is used.

## Files

- `internet-apn.mobileconfig`: the profile. Released as `V1` for testing.
- `experiments/`: test-only profiles and the test procedure. See
  [experiments/README.md](experiments/README.md).
- `tools/validate.py`: structure check for every profile in the repo.

## Install on an iPhone

1. Open the link to `internet-apn.mobileconfig` in Safari and allow the
   download.
2. Open Settings, tap **Profile Downloaded**, then **Install**.
3. Enter the three lines the profile cannot set, under
   Settings > Mobile Service > Mobile Data Network (with two SIMs: select the
   Telavox SIM first):
   - MMS: APN = `mms`, MMSC = `http://mms.media`
   - Personal Hotspot: APN = `internet`
4. Restart the phone, then turn on MMS Messaging under
   Settings > Apps > Messages.

Step 3 has not been confirmed on a phone with the profile installed. It is
check E0 in the experiments.

To remove: Settings > General > VPN & Device Management > the profile >
Remove Profile. A phone can hold only one profile with a cellular payload, so
remove one before installing another.

## Before a customer release

- Replace the `com.example...` identifiers with ones under a domain Telavox
  owns. Once customers have a profile installed, keep its identifier unchanged
  so that a new version replaces the old one.
- Sign the profile. Unsigned, iOS shows it as "Not Signed".

## Check the profiles

```
python tools/validate.py
```

## References

- [Cellular payload](https://developer.apple.com/documentation/devicemanagement/cellular)
  and [its APN keys](https://developer.apple.com/documentation/devicemanagement/cellular/apnsitem)
- [Legacy APN payload](https://developer.apple.com/documentation/devicemanagement/apn) (deprecated)
- [Apple engineer on the Personal Hotspot APN](https://developer.apple.com/forums/thread/709419)
- [View and edit your APN](https://support.apple.com/en-us/102483)
