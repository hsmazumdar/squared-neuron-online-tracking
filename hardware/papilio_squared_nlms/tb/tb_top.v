// tb_top.v - end-to-end UART test of papilio_sqnlms_top (fast baud: CLKS_PER_BIT=8).
// Loads all 512 registers over 'W', replays NS samples over 'S', checks 'D' replies
// (prediction + cycle count) and then reads every state register back over 'R'.
`timescale 1ns/1ps
`include "params.vh"
`define NS 4
module tb_top;
    localparam integer CPB = 8; localparam integer BIT = CPB * 10;
    reg clk = 0; always #5 clk = ~clk;
    reg rxl = 1; wire txl, led;
    papilio_sqnlms_top #(.CLKS_PER_BIT(CPB), .WD(`WD), .F(`F), .FR(`FR), .ALGO_ID(9), .PROG_FILE("prog.mem")) dut (
        .clk(clk), .rx(rxl), .tx(txl), .led(led));
    reg [31:0] initm [0:511];
    reg [31:0] vec [0:`NSAMP*`REC-1];
    reg [7:0] rb [0:4095]; integer rc = 0;
    integer b, n, i, base, bad = 0, k0;
    reg [7:0] tmp; reg [31:0] w;
    always begin : RX
        @(negedge txl); #(BIT + BIT / 2);
        for (b = 0; b < 8; b = b + 1) begin tmp[b] = txl; #(BIT); end
        rb[rc] = tmp; rc = rc + 1;
    end
    task sb(input [7:0] d); integer j; begin
        rxl = 0; #(BIT); for (j = 0; j < 8; j = j + 1) begin rxl = d[j]; #(BIT); end rxl = 1; #(BIT); end endtask
    task sw(input [31:0] d); begin sb(d[7:0]); sb(d[15:8]); sb(d[23:16]); sb(d[31:24]); end endtask
    task waitn(input integer m); begin wait (rc >= m); #(BIT * 2); end endtask
    function [31:0] w32(input integer at); w32 = {rb[at + 3], rb[at + 2], rb[at + 1], rb[at]}; endfunction
    initial begin
        $readmemh("init.mem", initm); $readmemh("vec.mem", vec);
        #2000;
        sb("V"); waitn(5);
        if (rb[0] != 8'hA6 || rb[3] != `WD || rb[4] != `F) begin bad = bad + 1; $display("V reply bad"); end
        for (i = 0; i < 512; i = i + 1) begin
            sb("W"); sb(i[7:0]); sb({7'd0, i[8]}); sw(initm[i]); waitn(rc + 1);
        end
        for (n = 0; n < `NS; n = n + 1) begin
            base = n * `REC; k0 = rc;
            sb("S"); for (i = 0; i < 17; i = i + 1) sw(vec[base + i]);
            waitn(k0 + 9);
            if (rb[k0] != 8'h44 || w32(k0 + 1) != vec[base + 17] || w32(k0 + 5) != `CYC) begin
                bad = bad + 1; $display("S reply mismatch n=%0d yhat=%h exp=%h cyc=%0d", n, w32(k0 + 1), vec[base + 17], w32(k0 + 5));
            end else $display("sample %0d: yhat=%h (exp %h) cycles=%0d OK", n, w32(k0 + 1), vec[base + 17], w32(k0 + 5));
        end
        base = (`NS - 1) * `REC;
        for (i = 0; i < `NST; i = i + 1) begin
            k0 = rc; sb("R"); sb((`STLO + i) & 255); sb((`STLO + i) >> 8); waitn(k0 + 4);
            if (w32(k0) != vec[base + 18 + i]) begin bad = bad + 1; if (bad < 5) $display("R mismatch reg %0d", `STLO + i); end
        end
        k0 = rc; sb("L"); sw(32'd3); waitn(k0 + 5);
        if (rb[k0] != 8'h4C || w32(k0 + 1) != 3 * `CYC) begin bad = bad + 1; $display("L reply bad cyc=%0d", w32(k0 + 1)); end
        else $display("loop x3: total cycles=%0d OK", w32(k0 + 1));
        $display("TOP_RESULT samples=%0d state_regs_read=%0d errors=%0d %s", `NS, `NST, bad, bad == 0 ? "PASS" : "FAIL");
        $finish;
    end
endmodule
