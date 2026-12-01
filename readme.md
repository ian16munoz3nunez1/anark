# Anark

TCP multifunction connection program

# Features

## Multiple file transferring

For version v1.5.0 and above the multiple file transfer
feature is available to transfer a folder from client
to server using the below command

```
mget <src> <dst>
```

## Image viewing

For version v1.4.0 and above the remote image viewing
featue is available to view remotely images from the
client side using the following command

```
img -i <img_filename>
```

## File sending to client

In version v1.3.0 and above the file sending feature is
available to send files from server to client using the
command as follows

```
put <src_file> <dst_file>
```

## File sending

In version v1.2.0 and above the file sending feature is
available to send files from client to server using the
command as follows

```
get <src_file> <dst_file>
```

## Command requests

In version v1.1.0 and above the command request option
is available to send commands to client and receive their
stdout.

To use this feature insert the command and press `enter`

## Message sending (Available in version v1.0.0)

Message sending from server to client through TCP
protocol available.

To use this feature just write the message and
press `enter`, to disconnect insert `q` and
press `enter`.
