# Recover your work in a new folder

This optional local route works without Git, a hosted account or access to the original AI assistant. Git history remains useful for undo. Files ignored by Git, such as buyer records and review media, need separate protection.

The ZIP contains **unencrypted private data**. Keep it in a private location you control outside the install. Never include it in the public repository, attach it to a support request or send it to a model. Use only your own trusted archives. The manifest detects changed bytes. It does not authenticate who created the archive or detect every secret inside a note.

## Preview before saving

Close the review queue and pause edits. Run from the install with your own destination. These examples assume an existing parent directory.

    python scripts/owner_archive.py export ../founder-records.zip

Review the file list, omitted items, sizes and destination locally. Do not include records from another person without authority. If acting as the assistant, show the named selection and ask permission for this exact private ZIP. Repeat the same command with --confirm and the revision from the approved preview. A changed inventory or existing archive stops the write.

## Verify recovery

    python scripts/owner_archive.py restore ../founder-records.zip ../recovered-records

Preview and inspect the manifest. A separate approval naming the new destination is needed. Repeat with --confirm and the new preview revision. The tool verifies file hashes before and after extraction. Never overwrite a current installation. The recovered folder contains data only. Open the records directly or compare them against a fresh compatible installation before bringing back approved files. Reconnect tools and enable any routines separately. Restored routines are renamed routines.disabled.json.

Check one real note, a corrected buyer record, a pending test and its original target. Check a media item against the corresponding review decision. Ask a second compatible assistant to use only the files needed for the chosen business. If anything is missing, keep the original folder and investigate.

## Coverage

The archive includes supported data files under core, brain, cadence, context, companies, capture, roles, network, clients, projects, drafts, content, knowledge, brands, system, memory and selected user subfolders, plus MEMORY.md. It includes the review database, supported media, work preferences, venture plans and buyer records. Keep media in the review folder so references stay relative. The archive has a 32 GiB total size limit.

The export excludes the software, Git history, credentials in known locations, hidden files, executable scripts, remote connections, the voice runtime, machine state and customizations outside the listed folders. Linked sources need manual review. Unsupported files inside these areas are listed as skipped, and so is any other folder or file of yours at the top level. A long list is counted by folder. Review anything outside these areas separately, including custom instructions, external project files, linked originals, remote-only assets and data held in connected tools. A successful export verifies the included inventory only.
