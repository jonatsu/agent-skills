# Factory provisioning

1. Start the station and run the device self-test. If it fails, stop and send the device for inspection.
2. Check the device serial number in the register. If it already exists, stop and flag the duplicate for review.
3. Use the device's existing provisioning key if present. Otherwise, create a key in the device's TPM.
4. Ask the signing service to sign the device certificate through its HSM.
5. Write the device record to the register. If the register refuses, leave the device pending and retry with its
   existing key. Before retrying, recheck whether the previous write succeeded.
6. Release the device only after the station confirms the record.
