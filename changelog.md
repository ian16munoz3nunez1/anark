# [1.6.0] - 2026-12-22

## Added

Feature implemented for Windows compatibility
using the `platform` library

# [1.5.0] - 2026-11-21

## Added

- `mget` function added to client and server to transfer
  multiple files through TCP connection using the
  command like `mget <src> <dst>`

# [1.4.0] - 2026-10-02

## Added

- `view_img` method added to client and server to view an
  image remotely using the command `img -i <img_filename>`

# [1.3.0] - 2026-09-28

## Added

- `recv_file` method added to client file to receive the file
  data and write it in a client side file

- `send_file` method added to server file to read data from a
  file and send it through the TCP connection to the client

- regex used to capture the command and arguments using
  command `put <src_file> <dst_file>`

# [1.2.0] - 2026-08-30

- `recv_file` method added to server file to receive the file
  data and write it in a file

- `send_file` method added to client file to read data from a
  file and send it through the TCP connection

- regex used to capture the command and arguments using
  command `get <src_file> <dst_file>`

# [1.1.0] - 2026-08-12

- Option enabled to send commands and receive their output

- New libraries imported: pickle, struct and subprocess

- The `recv_data` method was added to server file to receive
  the command's data stdout from the client

- The `send_data` method was added to client file to send
  the stdout of the requested command

- Message sending feature removed

# [1.0.0] - 2026-08-04

- Message sending from server to client available
