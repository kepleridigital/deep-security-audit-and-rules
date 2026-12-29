# File upload and download (FILE) [H]

Applies when: the project accepts files from other people (uploads), or passes files that one user supplied on to other users or over a network.
Look for: `multer`, `formidable`, `busboy`, `multipart/form-data`, `<input type="file">`, object storage SDKs and presigned URLs, zip and tar libraries, image processing.
Skip when: no upload and no user-supplied files; a local program that only opens its own user's files (then LOCAL-66).

- FILE-1 Allowlist extensions. Check that content matches the extension (magic bytes) and the declared type. Reject double extensions and polyglots.
- FILE-2 Enforce size per file, quota per user, image dimensions and pixel count before processing.
- FILE-3 Store under server-generated names, outside the web root or in object storage. Uploaded files are never executed.
- FILE-4 Serve from a separate origin with `Content-Disposition: attachment`, `X-Content-Type-Options: nosniff` and a fixed safe type.
- FILE-5 Archives: check total uncompressed size and file count before extracting. Reject path traversal entries and symlinks.
- FILE-6 SHOULD scan untrusted files for malware, re-encode images, and strip metadata (location, device).
- FILE-7 Downloads check authorization per file (AUTHZ-3).

## Tests

wrong magic bytes, double extensions, oversize files, archive bombs and traversal names are rejected; stored names are server generated; uploads are not reachable or executable from the web root.

## Read more

- [V5 File Handling](../reference/asvs-5.0/en/0x14-V5-File-Handling.md)
- [File Upload](../reference/cheatsheets/cheatsheets/File_Upload_Cheat_Sheet.md)
