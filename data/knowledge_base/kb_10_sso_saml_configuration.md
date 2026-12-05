# Troubleshooting SAML SSO Login Errors

- **Category:** Account & Login
- **Tags:** sso, saml, okta, azure ad, acs url

## Overview & Resolution

Common SAML errors such as 'Invalid NameID' or 'Assertion Expired' occur when the Identity Provider's ACS URL, Entity ID, or system clock drifts out of sync. Confirm the NameID format is set to EmailAddress and re-upload the latest X.509 certificate under Settings > Security > Single Sign-On before testing.
