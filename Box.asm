// Box.asm
// Name: Aditya Arya | Roll No: 2501350072 | K = 72
// Start Row: 72 (SCREEN + 32 * 72 = SCREEN + 2304 = 18688)
// Size: 20 rows tall, 16 pixels (1 word) wide from left edge

(CHECK_KEY)
    @KBD
    D=M
    @KEY_UP
    D;JEQ

    // Key pressed -> black (-1)
    @shade
    M=-1
    @RENDER
    0;JMP

(KEY_UP)
    // Key released -> white (0)
    @shade
    M=0

(RENDER)
    // Base address = SCREEN + 2304
    @SCREEN
    D=A
    @2304
    D=D+A
    @screen_ptr
    M=D

    // Height = 20 rows
    @20
    D=A
    @rows_left
    M=D

(ROW_STEP)
    @rows_left
    D=M
    @CHECK_KEY
    D;JEQ

    // Write 1 word (16 pixels) for current row
    @shade
    D=M
    @screen_ptr
    A=M
    M=D

    // Advance to next row (+32 words)
    @32
    D=A
    @screen_ptr
    M=M+D

    @rows_left
    M=M-1

    @ROW_STEP
    0;JMP