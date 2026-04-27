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
    ; t1 = x * 2
    mov rax, [rbp-8]
    mov rbx, rax
    mov rax, 2
    imul rax, rbx
    mov [rbp-16], rax
    ; t2 = t1 + 5
    mov rax, [rbp-16]
    mov rbx, rax
    mov rax, 5
    add rax, rbx
    mov [rbp-24], rax
    ; y = t2
    mov rax, [rbp-24]
    mov [rbp-32], rax
    ; t3 = y > 20
    mov rax, [rbp-32]
    mov rbx, rax
    mov rax, 20
    cmp  rbx, rax
    setg al
    movzx rax, al
    mov [rbp-40], rax
    ; iffalse t3 goto L1
    mov rax, [rbp-40]
    cmp rax, 0
    je  L1
    ; print y
    mov rax, [rbp-32]
    mov  rsi, rax
    lea  rdi, [rel fmt_int]
    xor  eax, eax
    call printf
    ; L1:
L1:
    xor eax, eax
    leave
    ret