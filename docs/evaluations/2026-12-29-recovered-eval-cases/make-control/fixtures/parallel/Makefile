CC = gcc
CFLAGS = -Wall -O2 -Iinclude -Igen

all: gen/version.h app

gen/version.h:
	mkdir -p gen
	sleep 1
	echo '#define VERSION "1.0"' > gen/version.h

app: src/main.o src/util.o
	$(CC) -o app src/main.o src/util.o

src/%.o: src/%.c
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -rf app src/*.o gen
