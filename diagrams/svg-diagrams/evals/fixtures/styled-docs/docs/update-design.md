# A/B Update Design

The update client installs a signed bundle into the inactive slot, switches the boot target, and reboots. A health
check after the reboot confirms the new slot; otherwise the bootloader falls back to the old one.

## Install Sequence

```mermaid
%%{init: {"sequence": {"actorMargin": 20, "width": 120, "messageFontSize": 11, "useMaxWidth": true}}}%%
sequenceDiagram
    participant T as Update<br/>trigger
    participant C as Update<br/>client
    participant Pre as Pre-install<br/>handler
    participant K as TPM key<br/>service
    participant S as Inactive<br/>slot
    participant D as Data<br/>partition
    participant E as Bootloader<br/>env
    participant B as Bootloader
    participant Post as Post-install<br/>handler
    participant H as Health<br/>check
    T->>C: start install<br/>(bundle path)
    C->>C: stage bundle<br/>in data partition
    C->>D: write staged<br/>bundle
    C->>K: request bundle<br/>verification key
    K-->>C: public key
    C->>C: verify bundle<br/>signature
    C->>Pre: run pre-install<br/>hook
    Pre-->>C: ok
    C->>S: erase inactive<br/>slot
    C->>S: write kernel<br/>image
    C->>S: write root<br/>filesystem
    C->>S: write application<br/>image
    C->>S: verify written<br/>hashes
    C->>D: migrate data<br/>schema marker
    C->>Post: run post-install<br/>hook
    Post-->>C: ok
    C->>E: set boot target<br/>to new slot
    C->>E: set boot attempts<br/>to 3
    C->>T: install done,<br/>rebooting
    T->>B: reboot
    B->>E: read boot target<br/>and attempts
    B->>E: decrement<br/>attempts
    B->>S: boot new slot
    S->>H: start health<br/>check
    H->>H: check services<br/>and network
    H->>E: mark slot<br/>good
    H->>C: report update<br/>confirmed
    C->>D: delete staged<br/>bundle
    Note over C: A bad signature or a failed write stops the install.<br/>A failed health check leaves attempts to run out, and the bootloader falls back.
```

## Update Flow

![Update flow](diagrams/update-flow.svg)
