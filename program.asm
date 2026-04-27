section .data
    fmt_int   db "%ld", 10, 0
    fmt_float db "%f",  10, 0

section .text
    global main
    extern printf

main:
    push rbp
    mov  rbp, rsp
    sub  rsp, 512
    ; x = 10
    mov rax, 10
    mov [rbp-8], rax
    ; pi = 3.14
    mov rax, [rbp-16]
    mov [rbp-24], rax
    ; ok = 1
    mov rax, 1
    mov [rbp-32], rax
    ; t1 = x * 2
    mov rax, [rbp-8]
    mov rbx, rax
    mov rax, 2
    imul rax, rbx
    mov [rbp-40], rax
    ; t2 = t1 + 5
    mov rax, [rbp-40]
    mov rbx, rax
    mov rax, 5
    add rax, rbx
    mov [rbp-48], rax
    ; y = t2
    mov rax, [rbp-48]
    mov [rbp-56], rax
    ; t3 = y > 20
    mov rax, [rbp-56]
    mov rbx, rax
    mov rax, 20
    cmp  rbx, rax
    setg al
    movzx rax, al
    mov [rbp-64], rax
    ; iffalse t3 goto L1
    mov rax, [rbp-64]
    cmp rax, 0
    je  L1
    ; print y
    mov rax, [rbp-56]
    mov  rsi, rax
    lea  rdi, [rel fmt_int]
    xor  eax, eax
    call printf
    ; L1:
L1:
    ; counter = 1
    mov rax, 1
    mov [rbp-72], rax
    ; L2:
L2:
    ; t4 = counter < 4
    mov rax, [rbp-72]
    mov rbx, rax
    mov rax, 4
    cmp  rbx, rax
    setl al
    movzx rax, al
    mov [rbp-80], rax
    ; iffalse t4 goto L3
    mov rax, [rbp-80]
    cmp rax, 0
    je  L3
    ; print counter
    mov rax, [rbp-72]
    mov  rsi, rax
    lea  rdi, [rel fmt_int]
    xor  eax, eax
    call printf
    ; t5 = counter + 1
    mov rax, [rbp-72]
    mov rbx, rax
    mov rax, 1
    add rax, rbx
    mov [rbp-88], rax
    ; counter = t5
    mov rax, [rbp-88]
    mov [rbp-72], rax
    ; goto L2
    jmp L2
    ; L3:
L3:
    ; t6 = 9
    mov rax, 9
    mov [rbp-96], rax
    ; z = t6
    mov rax, [rbp-96]
    mov [rbp-104], rax
    ; print z
    mov rax, [rbp-104]
    mov  rsi, rax
    lea  rdi, [rel fmt_int]
    xor  eax, eax
    call printf
    xor eax, eax
    leave
    ret