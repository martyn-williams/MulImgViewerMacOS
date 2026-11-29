#define _XOPEN_SOURCE 700
#include <dirent.h>
#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#include <hfs/hfsplus.h>
#include <hfs/hfslib.h>
#include "abstractfile.h"

char endianness;

static int populate_dir(Volume *vol, const char *host_dir, const char *hfs_dir) {
    DIR *dp = opendir(host_dir);
    if (!dp) {
        fprintf(stderr, "opendir failed: %s (%s)\n", host_dir, strerror(errno));
        return 1;
    }
    struct dirent *ent;
    while ((ent = readdir(dp)) != NULL) {
        if (strcmp(ent->d_name, ".") == 0 || strcmp(ent->d_name, "..") == 0) continue;

        char host_path[PATH_MAX];
        char hfs_path[PATH_MAX];
        snprintf(host_path, sizeof(host_path), "%s/%s", host_dir, ent->d_name);
        if (strcmp(hfs_dir, "/") == 0)
            snprintf(hfs_path, sizeof(hfs_path), "/%s", ent->d_name);
        else
            snprintf(hfs_path, sizeof(hfs_path), "%s/%s", hfs_dir, ent->d_name);

        struct stat st;
        if (lstat(host_path, &st) != 0) {
            fprintf(stderr, "lstat failed: %s (%s)\n", host_path, strerror(errno));
            closedir(dp);
            return 1;
        }

        if (S_ISLNK(st.st_mode)) {
            char target[PATH_MAX];
            ssize_t n = readlink(host_path, target, sizeof(target) - 1);
            if (n < 0) {
                fprintf(stderr, "readlink failed: %s\n", host_path);
                closedir(dp);
                return 1;
            }
            target[n] = '\0';
            makeSymlink(hfs_path, target, vol);
        } else if (S_ISDIR(st.st_mode)) {
            newFolder(hfs_path, vol);
            chmodFile(hfs_path, st.st_mode & 0777, vol);
            if (populate_dir(vol, host_path, hfs_path) != 0) {
                closedir(dp);
                return 1;
            }
        } else if (S_ISREG(st.st_mode)) {
            FILE *fp = fopen(host_path, "rb");
            if (!fp) {
                fprintf(stderr, "fopen failed: %s\n", host_path);
                closedir(dp);
                return 1;
            }
            AbstractFile *af = createAbstractFileFromFile(fp);
            add_hfs(vol, af, hfs_path);
            chmodFile(hfs_path, st.st_mode & 0777, vol);
        }
    }
    closedir(dp);
    return 0;
}

int main(int argc, char **argv) {
    short int _w = 1;
    endianness = (*(char *)&_w) ? IS_LITTLE_ENDIAN : IS_BIG_ENDIAN;
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <raw.hfs> <source_dir>\n", argv[0]);
        return 2;
    }
    hfs_setsilence(1);
    io_func *io = openFlatFile(argv[1]);
    if (!io) {
        fprintf(stderr, "Cannot open HFS+ image: %s\n", argv[1]);
        return 1;
    }
    Volume *vol = openVolume(io);
    if (!vol) {
        fprintf(stderr, "Cannot open HFS+ volume: %s\n", argv[1]);
        CLOSE(io);
        return 1;
    }
    int rc = populate_dir(vol, argv[2], "/");
    closeVolume(vol);
    CLOSE(io);
    return rc;
}
