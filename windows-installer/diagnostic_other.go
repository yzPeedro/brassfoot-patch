//go:build !windows

package main

func fileInUse(err error) bool {
	return false
}
