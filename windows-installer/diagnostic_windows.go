//go:build windows

package main

import (
	"errors"
	"syscall"
)

const (
	errorSharingViolation syscall.Errno = 32
	errorLockViolation    syscall.Errno = 33
)

func fileInUse(err error) bool {
	var code syscall.Errno
	return errors.As(err, &code) && (code == errorSharingViolation || code == errorLockViolation)
}
