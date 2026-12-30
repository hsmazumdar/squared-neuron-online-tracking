// tb_core.v - replays model/gen_vectors.py vectors into sqnlms_core through the
// external register port, asserts bit-exact prediction (before update) and full
// weight state after every update, and checks the cycle count against the model.
`timescale 1ns/1ps
`include "params.vh"
module tb_core;
    reg clk = 0; always #5 clk = ~clk;
    reg rst_n = 0, start = 0, ext_we = 0;
    reg [8:0] ext_addr = 0; reg [31:0] wdat32 = 0;
    wire busy, done; wire [31:0] cycles; wire [`WD-1:0] rdata;
    sqnlms_core #(.WD(`WD), .F(`F), .FR(`FR), .PROG_FILE("prog.mem")) dut (
        .clk(clk), .rst_n(rst_n), .start(start), .busy(busy), .done(done), .cycles(cycles),
        .ext_we(ext_we), .ext_addr(ext_addr), .ext_wdata(wdat32[`WD-1:0]), .ext_rdata(rdata));
    reg [31:0] initm [0:511];
    reg [31:0] vec [0:`NSAMP*`REC-1];
    integer n, i, base, bad_y, bad_w, bad_c, cmin, cmax;
    wire [`WD-1:0] dummy = 0;
    task wr(input [8:0] a, input [31:0] d); begin
        @(negedge clk); ext_addr = a; wdat32 = d; ext_we = 1; @(negedge clk); ext_we = 0; end endtask
    task rd(input [8:0] a); begin
        @(negedge clk); ext_addr = a; @(negedge clk); @(negedge clk); end endtask
    initial begin
        $readmemh("init.mem", initm); $readmemh("vec.mem", vec);
        bad_y = 0; bad_w = 0; bad_c = 0; cmin = 32'h7fffffff; cmax = 0;
        repeat (5) @(negedge clk); rst_n = 1; repeat (2) @(negedge clk);
        for (i = 0; i < 512; i = i + 1) wr(i, initm[i]);
        for (n = 0; n < `NSAMP; n = n + 1) begin
            base = n * `REC;
            for (i = 0; i < 17; i = i + 1) wr(i, vec[base + i]);
            @(negedge clk); start = 1; @(negedge clk); start = 0;
            wait (done); @(negedge clk);
            if (cycles < cmin) cmin = cycles; if (cycles > cmax) cmax = cycles;
            if (cycles != `CYC) bad_c = bad_c + 1;
            rd(20);
            if (rdata !== vec[base + 17][`WD-1:0]) begin
                bad_y = bad_y + 1;
                if (bad_y < 5) $display("yhat mismatch n=%0d rtl=%h exp=%h", n, rdata, vec[base + 17]);
            end
            for (i = 0; i < `NST; i = i + 1) begin
                rd(`STLO + i);
                if (rdata !== vec[base + 18 + i][`WD-1:0]) begin
                    bad_w = bad_w + 1;
                    if (bad_w < 5) $display("state mismatch n=%0d reg=%0d rtl=%h exp=%h", n, `STLO + i, rdata, vec[base + 18 + i]);
                end
            end
        end
        $display("RESULT samples=%0d yhat_mismatch=%0d state_word_mismatch=%0d (of %0d) cycles_min=%0d cycles_max=%0d cycle_model=%0d cycle_mismatch=%0d %s",
                 `NSAMP, bad_y, bad_w, `NSAMP*`NST, cmin, cmax, `CYC, bad_c,
                 (bad_y == 0 && bad_w == 0 && bad_c == 0) ? "PASS" : "FAIL");
        $finish;
    end
endmodule
