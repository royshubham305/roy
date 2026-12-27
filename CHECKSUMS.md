# Release checksums

Every release publishes a SHA256 checksum for each download, so anyone
can prove the file they got is the file that was published. On Linux
or macOS run sha256sum or shasum -a 256 on the file and compare. On
Windows run certutil -hashfile file SHA256.

## Roy 0.41

roy-0.41-linux-x86_64  f6de20efcf39da25d90794b017ebe6d2e42a3ab71027d878fefab5848eed6626
roy-0.41-macos-arm64  8844c3ede8ac93fdf3bcc1145cb9d2a67fd61c988525199bd9f7ba700d2cd723
roy-0.41-setup.exe  363a984fbeeb1556f23931950645b94034e3f54e6834e35b86630f26a259943b

## Making checksums for a new release

After building the three downloads and before publishing, run
sha256sum on each file, paste the three lines under a new heading in
this file, and attach the same lines to the release notes.
