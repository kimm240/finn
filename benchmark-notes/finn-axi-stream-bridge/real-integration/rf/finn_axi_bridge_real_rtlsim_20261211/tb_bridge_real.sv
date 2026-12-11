`timescale 1ns/1ps
module tb_bridge_real;
 reg clk=0, resetn=0;
 reg [11:0] awaddr=0, araddr=0;
 reg awvalid=0,wvalid=0,bready=0,arvalid=0,rready=0;
 reg [31:0] wdata=0; reg [3:0] wstrb=15;
 wire awready,wready,bvalid,arready,rvalid;
 wire [1:0] bresp,rresp; wire [31:0] rdata;
 wire [7:0] tx_data; wire tx_valid; wire tx_ready;
 wire [31:0] rx_data; wire rx_valid; wire rx_ready;
 reg [7:0] input_vectors [0:767]; reg [31:0] expected_vectors [0:32];
 integer count=0,rx_index=0,tick=0,sample,i; reg emitting=0; reg [31:0] value;
 finn_axi_bridge dut(.s_axi_aclk(clk),.s_axi_aresetn(resetn),
 .s_axi_awaddr(awaddr),.s_axi_awvalid(awvalid),.s_axi_awready(awready),
 .s_axi_wdata(wdata),.s_axi_wstrb(wstrb),.s_axi_wvalid(wvalid),.s_axi_wready(wready),
 .s_axi_bresp(bresp),.s_axi_bvalid(bvalid),.s_axi_bready(bready),
 .s_axi_araddr(araddr),.s_axi_arvalid(arvalid),.s_axi_arready(arready),
 .s_axi_rdata(rdata),.s_axi_rresp(rresp),.s_axi_rvalid(rvalid),.s_axi_rready(rready),
 .to_finn_tdata(tx_data),.to_finn_tvalid(tx_valid),.to_finn_tready(tx_ready),
 .from_finn_tdata(rx_data),.from_finn_tvalid(rx_valid),.from_finn_tready(rx_ready));
 always #5 clk=~clk;
 initial begin #30000000; $fatal(1,"global watchdog"); end
 finn_design_wrapper finn(.ap_clk(clk), .ap_rst_n(resetn),
 .s_axis_0_tdata(tx_data), .s_axis_0_tvalid(tx_valid), .s_axis_0_tready(tx_ready),
 .m_axis_0_tdata(rx_data), .m_axis_0_tvalid(rx_valid), .m_axis_0_tready(rx_ready), .sim_finish(1'b0));
 task automatic send_aw(input [11:0] a); begin @(negedge clk); awaddr=a; awvalid=1; do @(posedge clk); while(!awready); @(negedge clk); awvalid=0; end endtask
 task automatic send_w(input [31:0] d); begin @(negedge clk); wdata=d; wvalid=1; do @(posedge clk); while(!wready); @(negedge clk); wvalid=0; end endtask
 task automatic wr(input [11:0] a,input [31:0] d,input bit rev,input [1:0] expect_resp);
 begin
  if(rev) begin send_w(d); send_aw(a); end else begin send_aw(a); send_w(d); end
  while(!bvalid) @(negedge clk);
  if(bresp!==expect_resp) $fatal(1,"write response %h %d",a,bresp);
  repeat(2) begin @(negedge clk); if(!bvalid || bresp!==expect_resp) $fatal(1,"write backpressure"); end
  bready=1; @(negedge clk); bready=0;
 end endtask
 task automatic rd(input [11:0] a,output [31:0] d,input [1:0] expect_resp);
 begin
  @(negedge clk); araddr=a; arvalid=1; do @(posedge clk); while(!arready);
  @(negedge clk); arvalid=0; while(!rvalid) @(negedge clk);
  if(rresp!==expect_resp) $fatal(1,"read response %h",a);
  d=rdata; repeat(2) begin @(negedge clk); if(!rvalid || rdata!==d) $fatal(1,"read backpressure"); end
  rready=1; @(negedge clk); rready=0;
 end endtask
 initial begin
  $readmemh("inputs.mem",input_vectors); $readmemh("expected.mem",expected_vectors);
  repeat(20) @(negedge clk); resetn=1; repeat(20) @(negedge clk);
  wr(12'h100,0,0,2); rd(12'h100,value,2);
  for(sample=0;sample<3;sample=sample+1) begin
   for(i=0;i<256;i=i+1) wr(12'h400+4*i,input_vectors[sample*256+i],i%2,0);
   wr(0,1,0,0); wr(12'h400,0,1,2); value=0;
   while(!value[0]) begin repeat(50) @(negedge clk); rd(0,value,0); end
   for(i=0;i<11;i=i+1) begin
    rd(12'h800+4*i,value,0);
    if(value!==expected_vectors[sample*11+i]) $fatal(1,"sample=%0d output=%0d got=%0d expected=%0d",sample,i,$signed(value),$signed(expected_vectors[sample*11+i]));
   end
   rd(4,value,0); if(value==0) $fatal(1,"zero cycle count");
   $display("SAMPLE_PASS %0d cycles=%0d",sample,value);
  end
  $display("TEST_PASS real FINN, 3 samples, 33 outputs, AXI read/write"); $finish;
 end
endmodule
