CC = gcc
CFLAGS = -Wall -O2 -Iinclude
SRCS = $(shell find src -name '*.c')
OBJS = $(SRCS:.c=.o)
PREFIX = /usr/local   # install prefix
.ONESHELL:
.PHONY: all clean dist-%

all: app

app: $(OBJS)
	$(CC) -o app $(OBJS)

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

docs:
	cd docs
	sphinx-build . _build
	echo built

dist-%:
	for f in $(OBJS); do echo packing $f; done
	tar czf app-$*.tar.gz app

install: app
	install -m 755 app $(PREFIX)/bin/app

clean:
	rm -f app $(OBJS)
