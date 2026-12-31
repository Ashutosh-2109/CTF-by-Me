#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

void reveal_terminal(void)
{
    puts("");
    puts("[+] MEMORY RECOVERY SUCCESSFUL");
    puts("----------------------------------------");
    puts("The local archive has been destroyed.");
    puts("");
    puts("REMOTE RECOVERY CHANNEL:");
    puts("http://YOUR-CTF-DOMAIN/terminal/");
    puts("");
    puts("SESSION: 47");
    puts("----------------------------------------");
}

void recovery_service(void)
{
    char buffer[64];

    puts("========================================");
    puts("       SYSTEM RECOVERY SERVICE");
    puts("========================================");
    puts("The original server is unavailable.");
    puts("Enter recovery data:");
    printf("> ");
    fflush(stdout);

    /*
     * Intentional vulnerability:
     * buffer = 64 bytes
     * read() accepts up to 256 bytes
     */
    read(STDIN_FILENO, buffer, 256);

    puts("");
    puts("[!] Invalid recovery data.");
    puts("[!] Recovery terminated.");
}

int main(void)
{
    setvbuf(stdout, NULL, _IONBF, 0);

    puts("");
    puts("***************************************");
    puts("        VANISHING SERVER v1.0");
    puts("***************************************");

    recovery_service();

    return 0;
}
